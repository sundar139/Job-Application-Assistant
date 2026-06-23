# Fit Scoring Workflow

## Overview
The fit scoring pipeline is deterministic and evidence-grounded. It consumes structured extraction objects and computes a weighted fit report with strict low-fit blocking behavior.

## Inputs
- Job description (`JDExtraction`)
- Candidate profile (`ProfileExtraction`)
- Candidate projects (`list[ProjectExtraction]`)
- Candidate experience (`list[ExperienceRoleExtraction]`)

## Scoring Dimensions
The overall score is the weighted sum of six dimensions:
- Essential skills and tools alignment: `40%`
- Project relevance: `20%`
- Experience and seniority alignment: `15%`
- Domain and industry relevance: `10%`
- Education, location, and work authorization fit: `10%`
- Soft skills, leadership, and communication evidence: `5%`

## Score Bands
- `low_fit`: `< 60`
- `borderline_fit`: `60-74.99`
- `good_fit`: `75-84.99`
- `strong_fit`: `>= 85`

## Hard Blocking Rule
If score is below `60`:
- `resume_generation_allowed = false`
- `cover_letter_generation_allowed = false`

## Persistence
Fit analysis results are persisted in:
- `fit_reports` table (`summary` stores serialized fit report JSON)
- `selected_projects` table (top project candidates when generation is allowed)

## API Endpoints
- `POST /api/chats/{chat_id}/fit-analysis`
- `GET /api/chats/{chat_id}/fit-analysis`
- `GET /api/chats/{chat_id}/fit-analysis/{fit_report_id}`

## Regression Coverage
Regression tests validate:
- strict low-fit blocking,
- weighted score consistency,
- deterministic project ranking order.
