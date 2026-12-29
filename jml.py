import csv, json, os
from datetime import datetime

ROLES = {
    "Sales": {"email", "crm"},
    "IT": {"email", "admin_portal"},
    "Finance": {"email", "payroll"},
}

state = {}
if os.path.exists("access.json"):
    with open("access.json") as f:
        state = json.load(f)

def log(event, name, added, removed):
    line = f"{datetime.now():%Y-%m-%d %H:%M} {event} {name} +{sorted(added)} -{sorted(removed)}"
    print(line)
    with open("audit.log", "a") as f:
        f.write(line + "\n")

with open("hr.csv", newline="") as f:
    for p in csv.DictReader(f):
        old = set(state.get(p["id"], []))
        active = p["status"] == "active"
        new = ROLES[p["department"]] if active else set()
        if old == new:
            continue
        event = "LEAVER" if not active else "MOVER" if old else "JOINER"
        log(event, p["name"], new - old, old - new)
        state[p["id"]] = sorted(new)

with open("access.json", "w") as f:
    json.dump(state, f, indent=2)
