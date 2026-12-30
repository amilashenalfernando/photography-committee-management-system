# Photography Committee Management System

A React 19 and Django application for scheduling photography crews. The committee agrees on availability outside the app. Managers record only the final crew, review the recipients, and confirm the duty.

## Example workflow

For a workshop starting at 09:00 with an 08:30 report time, the system checks for clashes from 08:30 through the end of coverage in Sri Lanka time. Two assigned photographers and four leadership contacts make up a six-address invitation list if all addresses are distinct. A leader who is also assigned appears only once in the guest list.

| Feature | How it works |
| --- | --- |
| Access | Two managers with equal permissions. Notification recipients do not automatically get access. |
| Roster | Excel preview and duplicate checks before import. |
| Scheduling | Drafts, overlap checks, reviewed updates and cancellations. |
| Calendar | Stable event identifiers and retry protection. Scheduling does not depend on RSVP. |
| Privacy | Only assigned photographers and designated leadership are included in the invitation list. |

## Architecture

React renders the interface from Django page data. Session cookies and CSRF-protected forms connect the browser to Django. Django validates assignments and records the confirmed operation before contacting Calendar. After a successful sync, it saves the updated schedule.

**Status:** Local demo using SQLite and simulated notifications. PostgreSQL and Google Calendar integration are supported by the code; no live deployment is presented here.

This public overview excludes the operational application, institutional artwork, real rosters and credentials.
