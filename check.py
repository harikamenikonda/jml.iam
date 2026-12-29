import csv, json
from datetime import datetime

CONFLICTS = [
    ({"payroll", "approve_payments"}, "could pay themselves"),
    ({"payroll", "admin_portal"}, "could change pay and hide it"),
]

with open("access.json") as f:
    state = json.load(f)

def decide(current, wanted):
    if not current:
        return "BLOCKED", "no active account"
    for pair, reason in CONFLICTS:
        if pair <= current | {wanted}:
            return "BLOCKED", reason
    return "APPROVED", "no conflict"

with open("requests.csv", newline="") as f:
    for r in csv.DictReader(f):
        current = set(state.get(r["id"], []))
        result, reason = decide(current, r["access"])
        line = f"{datetime.now():%Y-%m-%d %H:%M} {result} {r['id']} {r['access']}: {reason}"
        print(line)
        with open("audit.log", "a") as log:
            log.write(line + "\n")
