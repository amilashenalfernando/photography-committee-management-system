# Photography Committee Management System

**Amila Fernando** · Full-stack portfolio · React 19, Django 5.2, SQLite · Developed with AI assistance

A photographer who finishes a workshop at 11:00 cannot report for the next event at 10:45, even if that event starts at 11:00. This runnable demo shows how I handle that scheduling problem, separate crew assignments from notification lists, and prevent duplicate confirmations.

![Local demo showing a two-person workshop and the assignment form](preview.png)

## Try it locally

Use Python 3.12 or 3.13. No cloud account, mail credentials or real roster is needed. The compiled frontend is included.

```sh
git clone https://github.com/amilashenalfernando/photography-committee-management-system.git
cd photography-committee-management-system
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Open [localhost](http://127.0.0.1:8000/). On Windows use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in PowerShell instead of the two environment commands.

**Local exercise only.** This edition has no login, runs with Django debug mode on loopback, and stores fictional assignments locally. Do not expose it on a network or enter real data.

## A 90-second walkthrough

1. Keep the default workshop times. Select Aya and Leo. Review shows **2 crew and 6 simulated recipients**: four leadership contacts do not count as photographers.
2. Check the confirmation box and save. The schedule now shows one duty. No email is sent.
3. Keep Aya on the same date. Change the title to Portraits, report to 10:45, start to 11:00 and end to 12:00. Review rejects the overlap.
4. Move report to 11:00. Review succeeds because adjacent intervals do not overlap.

## How it works

```mermaid
sequenceDiagram
    participant R as React editor
    participant D as Django
    participant S as SQLite
    R->>D: POST crew and schedule with CSRF token
    D->>S: Check shared crew and overlapping coverage
    D-->>R: Signed review and simulated recipients
    R->>D: Confirm reviewed operation
    D->>S: Recheck conflicts and save once in transaction
    D-->>R: Refresh schedule
```

- [React editor](frontend/main.jsx) keeps edits in browser state. Review does not create a booking.
- [Django views](crew/views.py) validate the roster and times. A signed review expires after ten minutes or a server restart. Signing protects integrity, not secrecy.
- [Duty model](crew/models.py) stores the day, three local times, a list of fictional crew IDs and a unique operation UUID. Replaying the same confirmation does not create another duty.
- [Regression tests](crew/tests.py) cover stale reviews, report-time conflicts, adjacent duties, invalid fields, CSRF and replay handling.

## Verify and rebuild

With the virtual environment active, run the following from the repository root. Node 22+ is needed only for frontend work.

```sh
python manage.py test
python manage.py makemigrations --check --dry-run
cd frontend
npm ci
npm test
npm run build
```

## What stays private

This is an independently written demonstration of the scheduling workflow, not a copy of the operational application. The wider project includes restricted manager accounts, Excel roster validation, PostgreSQL configuration and a Google Calendar adapter. This repository contains no institutional artwork, real rosters, OAuth credentials or external delivery code. It does not claim a production deployment.
