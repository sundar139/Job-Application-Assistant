# Application Strategy

The application strategy package helps you apply intelligently after fit analysis,
résumé generation, cover letter generation, and rendering are complete. Everything is
generated deterministically from your own source documents and stays grounded in the
résumé, cover letter, fit report, and the four selected projects.

## When strategy is available

Strategy generation requires a fit report. Behavior depends on the fit score band:

| Score | Band | Behavior |
| --- | --- | --- |
| Below 60 | Low fit | No apply recommendation. Gap-closing and upskilling plan, future networking suggestions. No submission emails. |
| 60–74 | Borderline | Selective application recommended, with explicit risk notes. |
| 75–84 | Good fit | Full strategy package, strengths and remaining gaps highlighted. |
| 85–100 | Strong fit | Full strategy package, networking support recommended. |

## The strategy package

A generated package contains:

- **Application strategy** — fit summary, recommendation, positioning statement,
  strengths to emphasize, risks and gaps, submission plan, follow-up plan, networking
  summary, materials checklist, timeline, and warnings.
- **Interview preparation** — likely screening questions, technical questions,
  behavioral questions, project deep-dive questions (grounded in the selected four
  projects), company and role questions (grounded in the job description), answer
  talking points, risk questions (grounded in critical gaps), questions to ask the
  interviewer, and a preparation checklist.
- **Emails** — all allowed email templates (see below).
- **Networking strategy** — see `docs/networking_rules.md`.

## Email types

Eight email types are supported:

1. `application_submission`
2. `recruiter_follow_up`
3. `networking`
4. `referral_request`
5. `alumni_outreach`
6. `hiring_manager_outreach`
7. `interview_thank_you`
8. `application_status_follow_up`

For low-fit roles, apply-oriented emails (`application_submission`,
`referral_request`, and the other submission-implying types) are blocked. Only
learning-oriented `networking` and `alumni_outreach` variants are produced.

## Email validation rules

Every generated email is validated against your source documents:

- **Subject** must be 50 characters or fewer.
- **Body** must be between 100 and 300 words.
- A **greeting** must be present.
- A **professional closing** must be present.
- **Placeholders** use bracket format, for example `[Recruiter Name]`,
  `[Hiring Manager Name]`, `[Date]`, `[Your Phone Number]`.
- Emails must not mention any project outside the four selected résumé projects.
- The **company name** must match the job description, résumé, and cover letter.
- The **job title** must match the job description, résumé, and cover letter.
- No unsupported numeric claims.
- Low-fit sources cannot produce an apply/submission recommendation.

## Cross-document consistency

The company name, job title, and the same four project names appear consistently
across the résumé, the cover letter, and every generated email. The generator never
invents recruiter names, hiring manager names, employees, alumni, referrals,
interviews, prior conversations, company addresses, phone numbers, emails, GitHub
links, metrics, skills, certifications, education, or publications. Unknown contact
details are always left as bracketed placeholders.

## Backend API endpoints

- `POST /api/strategy/generate` — direct strategy generation from structured JSON.
- `POST /api/chats/{chat_id}/strategy/generate` — generate and persist a package.
- `GET /api/chats/{chat_id}/strategy/latest` — latest persisted package.
- `POST /api/emails/generate` — direct email generation.
- `POST /api/chats/{chat_id}/emails/generate` — generate and persist emails.
- `GET /api/chats/{chat_id}/emails` — list generated emails.

## Desktop UI

Open a chat and select the **Strategy** tab in the artifact panel. Click
**Generate strategy** to build the package, then move between the **Strategy**,
**Emails**, **Interview prep**, and **Networking** sub-tabs. Email text can be copied
to the clipboard, and email validation warnings are shown inline. For low-fit roles,
apply-oriented emails are blocked and the gap-closing strategy is shown instead.

## Backend test commands

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
.\.venv\Scripts\python.exe -m pytest tests\unit\test_email_contracts.py tests\unit\test_email_generator.py tests\unit\test_email_validator.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_application_strategy_generator.py tests\unit\test_interview_prep_generator.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_strategy_api.py
.\.venv\Scripts\python.exe -m pytest tests\regression
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m compileall app
```

## Desktop test commands

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\apps\desktop"
npm run typecheck
npm run lint
npm run test
npm run test:e2e
npm run build
```

## Not yet implemented

The evaluation dashboard and analytics are not complete yet.
