import csv, json
from datetime import datetime

with open("access.json") as f:
    approved = json.load(f)

with open("hr.csv", newline="") as f:
    people = {p["id"]: p for p in csv.DictReader(f)}

result = {}
with open("agents.csv", newline="") as f:
    for a in csv.DictReader(f):
        has = set(a["access"].split(";"))
        owner = people.get(a["owner_id"])
        if owner is None:
            keep, action = set(), "DISABLED (no owner)"
        elif owner["status"] != "active":
            keep, action = set(), f"DISABLED (owner {owner['name']} left)"
        else:
            keep = has & set(approved.get(a["owner_id"], []))
            removed = sorted(has - keep)
            action = f"TRIMMED {removed}" if removed else "OK"
        result[a["agent"]] = sorted(keep)
        line = f"{datetime.now():%Y-%m-%d %H:%M} AGENT {a['agent']}: {action}"
        print(line)
        with open("audit.log", "a") as log:
            log.write(line + "\n")

with open("agent_access.json", "w") as f:
    json.dump(result, f, indent=2)
