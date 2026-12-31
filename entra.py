"""Make Microsoft Entra ID match hr.csv.

python entra.py           preview only, changes nothing
python entra.py --apply   make the changes

Safety: only touches users named jml-<id> and the groups listed in GROUPS.
"""
import csv, os, secrets, sys, time
from datetime import datetime
import requests

GRAPH = "https://graph.microsoft.com/v1.0"
APPLY = "--apply" in sys.argv

# Left: department in hr.csv. Right: the group's exact name in Entra.
GROUPS = {
    "Finance": "JML-Finance",
    "IT": "JML-IT",
    "Sales": "JML-Sales",
}


def load_env():
    """Read the tenant ID, client ID and secret from .env, whatever the exact names."""
    if not os.path.exists(".env"):
        sys.exit("No .env file here. Run this from the jml.iam folder.")
    cfg = {}
    with open(".env", encoding="utf-8-sig") as f:
        for line in f:
            if "=" not in line or line.strip().startswith("#"):
                continue
            key, value = line.split("=", 1)
            key, value = key.upper(), value.strip().strip("\"'")
            if "SECRET" in key and "SECRET_ID" not in key:
                cfg["secret"] = value
            elif "TENANT" in key:
                cfg["tenant_id"] = value
            elif "CLIENT" in key and "SECRET" not in key or "APP_ID" in key:
                cfg["client_id"] = value
    missing = [k for k in ("tenant_id", "client_id", "secret") if not cfg.get(k)]
    if missing:
        sys.exit(f"Missing from .env: {missing}")
    return cfg


def sign_in(cfg):
    """Sign in as the app, not as a person."""
    r = requests.post(
        f"https://login.microsoftonline.com/{cfg['tenant_id']}/oauth2/v2.0/token",
        timeout=30, data={"client_id": cfg["client_id"], "client_secret": cfg["secret"],
                          "scope": "https://graph.microsoft.com/.default",
                          "grant_type": "client_credentials"})
    if not r.ok:
        sys.exit(f"Sign-in failed: {r.json().get('error_description', r.text)}")
    return r.json()["access_token"]


def find_domain():
    """Get yourname.onmicrosoft.com from the users already in the tenant."""
    for u in get_all("/users?$select=userPrincipalName"):
        domain = u["userPrincipalName"].split("@")[-1]
        if domain.endswith(".onmicrosoft.com"):
            return domain
    sys.exit("Could not find your .onmicrosoft.com domain.")


def call(method, path, body=None):
    """Call Graph. Entra needs a few seconds to see new objects, so retry 404s."""
    url = path if path.startswith("http") else GRAPH + path
    for attempt in range(6):
        r = requests.request(method, url, json=body, timeout=30,
                             headers={"Authorization": f"Bearer {TOKEN}"})
        if r.status_code not in (404, 429, 503) or attempt == 5:
            break
        time.sleep(int(r.headers.get("Retry-After", 5)))
    if not r.ok:
        sys.exit(f"{method} {path} failed ({r.status_code}): {r.text}")
    return r.json() if r.content else {}


def get_all(path):
    items = []
    while path:
        page = call("GET", path)
        items += page["value"]
        path = page.get("@odata.nextLink")
    return items


def change(message, *request):
    """Print a change. With --apply, also make it and write it to the audit log."""
    if not APPLY:
        print("WOULD", message)
        return {}
    result = call(*request)
    line = f"{datetime.now():%Y-%m-%d %H:%M} ENTRA {message}"
    print(line)
    with open("audit.log", "a") as f:
        f.write(line + "\n")
    return result


def main(domain):
    with open("hr.csv", newline="") as f:
        people = list(csv.DictReader(f))

    users = {u["userPrincipalName"].split("@")[0].lower(): u for u in get_all(
        "/users?$filter=startsWith(userPrincipalName,'jml-')"
        "&$select=id,userPrincipalName,accountEnabled,department")}

    # 1. Find the groups. They must already exist in Entra.
    found = {g["displayName"]: g["id"] for g in get_all("/groups?$select=id,displayName")}
    missing = [name for name in GROUPS.values() if name not in found]
    if missing:
        sys.exit(f"Not found in Entra: {missing}\nGroups you have: {sorted(found)}\n"
                 "Create them, or put your own group names in GROUPS at the top.")
    groups = {name: found[name] for name in GROUPS.values()}
    members = {name: {m["id"] for m in get_all(f"/groups/{gid}/members?$select=id")}
               for name, gid in groups.items()}

    # 2. Make each person match HR
    for p in people:
        login, name = f"jml-{p['id']}", p["name"]
        user = users.get(login)
        active = p["status"] == "active"
        if user is None and not active:
            continue

        if user is None:
            uid = change(f"JOINER {name}: create {login}", "POST", "/users", {
                "accountEnabled": True, "displayName": name, "mailNickname": login,
                "userPrincipalName": f"{login}@{domain}", "department": p["department"],
                "passwordProfile": {"forceChangePasswordNextSignIn": True,
                                    "password": secrets.token_urlsafe(24) + "aA1!"}}).get("id")
        else:
            uid = user["id"]
            if active and not user["accountEnabled"]:
                change(f"REHIRE {name}: enable account", "PATCH", f"/users/{uid}",
                       {"accountEnabled": True})
            if not active and user["accountEnabled"]:
                change(f"LEAVER {name}: disable account", "PATCH", f"/users/{uid}",
                       {"accountEnabled": False})
                change(f"LEAVER {name}: end all sessions", "POST",
                       f"/users/{uid}/revokeSignInSessions")
            if active and user["department"] != p["department"]:
                change(f"MOVER {name}: department {user['department']} -> {p['department']}",
                       "PATCH", f"/users/{uid}", {"department": p["department"]})

        # 3. Make group membership match the department. Remove first, then add.
        want = {GROUPS[p["department"]]} if active else set()
        have = {g for g, ids in members.items() if uid and uid in ids}
        for g in sorted(have - want):
            change(f"REMOVE {name} from {g}", "DELETE", f"/groups/{groups[g]}/members/{uid}/$ref")
        for g in sorted(want - have):
            change(f"ADD {name} to {g}", "POST", f"/groups/{groups[g]}/members/$ref",
                   {"@odata.id": f"{GRAPH}/directoryObjects/{uid}"})

    print("Done." if APPLY else "Preview only. Run again with --apply to make these changes.")


if __name__ == "__main__":
    TOKEN = sign_in(load_env())
    main(find_domain())
