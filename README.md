# JML-IAM: Identity Lifecycle for People and AI Agents

A Python tool that gives, changes and removes access when people
join, move or leave, and does the same for the AI agents they own.

## Why I built it
Old access that is never removed is a security risk. AI agents add
to it, because they can keep running after their owner leaves.

## What it does
| File | Purpose |
|---|---|
| jml.py | Handles joiners, movers and leavers from HR data |
| check.py | Blocks risky access combinations (Separation of Duties) |
| review.py | Finds leftover access, active leavers and orphaned accounts |
| agents.py | Disables or trims AI agents based on their human owner |

## Example output
```
MOVER Ash +['payroll'] -['crm']
LEAVER Nikk +[] -['admin_portal', 'email']
BLOCKED 101 approve_payments: could pay themselves
AGENT server-bot: DISABLED (owner Nikk left)
```

## How to run
```
python jml.py
python check.py
python review.py
python agents.py
```

## IAM concepts used
Least privilege, role-based access, Separation of Duties,
access reviews, orphaned accounts, non-human identities
## Connecting it to Microsoft Entra ID
The first version only worked on CSV files, so I connected it to a
real Entra ID test tenant. `entra.py` reads the HR file, checks what
is in Entra, and fixes whatever doesn't match.

I tested it with three made-up employees:

- **Joiners:** Ash, Nikk and sumi got accounts and were added to
  their department groups.
- **Mover:** sumi went from Finance to Sales. Her Finance access was
  removed before her Sales access was added.
- **Leaver:** Nikk left, so his account was disabled, his sessions
  were ended and he was removed from the IT group.

It shows a preview first and changes nothing until I add `--apply`:

```
pip install requests
python entra.py
python entra.py --apply
```

To run it, you need an Entra app registration, three groups
(JML-Finance, JML-IT, JML-Sales) and a `.env` file with your tenant
ID, client ID and client secret. My `.env` is not in this repo.

## What I learned
- Disabling an account isn't enough. Open sessions need to be ended too.
- Movers are easy to miss, because old access stays unless someone
  removes it.
- A client secret has an ID and a Value. I used the wrong one at
  first, and sign-in failed until I fixed it.

## Limitations
- The employees and AI agents are sample data.
- `entra.py` doesn't run the Separation of Duties check yet.
- It uses a client secret. A certificate would be safer in a real company.

## Next step
Run the Separation of Duties check before anything changes in Entra.



## Screenshots

<img width="716" height="601" alt="JOINER" src="https://github.com/user-attachments/assets/966edba0-8a1c-4647-9e8c-01a7432d45c2" />
### Full run: joiners, mover and leaver

### Group members after joining

### sumi moved to Sales

### Nikk's account disabled
<img width="737" height="365" alt="terminal output , jml" src="https://github.com/user-attachments/assets/8ddb3ec8-9c43-41da-9832-42943c2aef53" />
<img width="1372" height="615" alt="nikk disabled " src="https://github.com/user-attachments/assets/67898bce-54a1-4d66-9ccb-0a68a9e7c772" />
<img width="670" height="722" alt="final  jml" src="https://github.com/user-attachments/assets/3a1a3a81-f91e-44b6-8a17-6d1a325aaa8b" />
<img width="1285" height="527" alt="sales,sumi jml" src="https://github.com/user-attachments/assets/3d306399-70fc-4e73-a897-163842aad0b0" />
