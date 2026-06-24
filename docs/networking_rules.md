# Networking Rules

The networking feature provides **manual search guidance only**. It helps you find the
right people to contact and gives you copy-and-paste search strings and outreach
templates. It does not interact with LinkedIn in any automated way.

## Hard prohibitions

- No LinkedIn scraping.
- No LinkedIn automation.
- No browser automation, crawlers, or bots.
- No LinkedIn API calls.
- No HTTP requests to `linkedin.com` from the app or its tests.

A regression test (`backend/tests/regression/test_linkedin_no_automation.py`) statically
scans the networking service for HTTP clients, browser drivers, and scraping tokens to
keep this guarantee enforced. A renderer end-to-end test also asserts that no request to
`linkedin.com` is made from the desktop UI.

## Manual search queries

The generator produces plain Google-style search strings, for example:

- `site:linkedin.com/in "Company Name" "Recruiter" "Job Title"`
- `site:linkedin.com/in "Company Name" "Talent Acquisition"`
- `site:linkedin.com/in "Company Name" "Hiring Manager" "Department"`
- `site:linkedin.com/in "Company Name" "Kennesaw State University"`
- `site:linkedin.com/in "Company Name" "Machine Learning Engineer"`

Role keywords are adapted from the job description. The Kennesaw State University alumni
query is only included when the candidate profile education supports KSU. You paste each
query into a search engine yourself.

## Networking strategy contents

- **Who to search for** — recruiter, talent acquisition, hiring manager, team lead,
  employees in the target department, alumni, and people in similar roles.
- **Search queries** — the manual strings above, each with a short rationale.
- **Priority order** — a deterministic ordering for outreach.
- **Message templates** — connection request, recruiter intro, and referral request,
  all using bracketed placeholders for unknown names.
- **Follow-up timeline** — Day 0 / Day 3 / Day 7 / Day 14 actions.
- **Contact tracking checklist** — how to record and progress each contact.
- **Manual-only warnings** — restated on every generated plan.

The generator never invents recruiter names, hiring managers, employees, alumni, or
referrals. Unknown contact details are always bracketed placeholders.

## Contact tracker

The contact tracker stores the people you find for each application. A contact has a
company, source, priority, status, optional name/role/email/LinkedIn URL, notes, and
follow-up dates. Allowed statuses are:

`to_find` → `found` → `contacted` → `replied` → `follow_up_due` → `closed`

Supported actions: add a contact, edit a contact, update status, add notes, set the
next follow-up date, and delete a contact. Status changes are recorded as contact
events. Nothing is synced to any external service.

### Backend API endpoints

- `POST /api/networking/linkedin-queries` — direct manual query generation (returns strings).
- `POST /api/chats/{chat_id}/networking/generate` — generate and persist a networking plan.
- `GET /api/chats/{chat_id}/networking/latest` — latest persisted plan.
- `GET /api/chats/{chat_id}/contacts` — list contacts.
- `POST /api/chats/{chat_id}/contacts` — create a contact.
- `PATCH /api/contacts/{contact_id}` — update status, notes, or follow-up.
- `DELETE /api/contacts/{contact_id}` — delete a contact.

## Desktop UI

The **Networking** sub-tab of the Strategy workspace shows the search queries with copy
buttons, the outreach templates, the follow-up timeline, and the contact tracker. The UI
clearly states that this is manual search only and that the app never scrapes or
automates LinkedIn.
