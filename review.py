import csv, json

with open("access.json") as f:
    approved = json.load(f)

with open("hr.csv", newline="") as f:
    people = {p["id"]: p for p in csv.DictReader(f)}

with open("accounts.csv", newline="") as f:
    for a in csv.DictReader(f):
        actual = set(a["access"].split(";"))
        person = people.get(a["id"])
        if person is None:
            print(f"HIGH   {a['id']}: no owner in HR, has {sorted(actual)}")
        elif person["status"] != "active":
            print(f"HIGH   {person['name']}: left but still has {sorted(actual)}")
        else:
            extra = actual - set(approved.get(a["id"], []))
            if extra:
                print(f"MEDIUM {person['name']}: leftover access {sorted(extra)}")
            else:
                print(f"OK     {person['name']}")
