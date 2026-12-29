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

## Limitations
Uses sample CSV data, not a live system. check.py logs decisions
but does not grant access yet.

## Next step
Connect to Microsoft Entra ID.

## Screenshots

<img width="716" height="601" alt="JOINER" src="https://github.com/user-attachments/assets/966edba0-8a1c-4647-9e8c-01a7432d45c2" />
