# Quality Metrics

The evaluation dashboard tracks 15 quality metrics. Each is computed from persisted local
records. When there is not enough data, the metric is returned as unavailable with a warning
(the UI shows “Not enough data”), never a fabricated zero.

| # | Metric | Definition |
| --- | --- | --- |
| 1 | `jd_parsing_accuracy` | Percentage of job-description extraction runs that pass required-field checks (logged `structured_extraction` rows for `job_description_extraction`). |
| 2 | `profile_extraction_accuracy` | Percentage of profile extraction runs that pass required-field checks. |
| 3 | `fit_score_consistency` | Of chats with repeated fit analyses, the percentage that produced identical scores. |
| 4 | `unsupported_claim_rate` | Unsupported claims (high + medium risk) divided by total assessed claims. |
| 5 | `hallucination_rate` | High-risk unsupported claims divided by total assessed claims. |
| 6 | `resume_compile_success_rate` | Successful résumé compiles divided by résumé compile attempts. |
| 7 | `cover_letter_compile_success_rate` | Successful cover letter compiles divided by cover letter compile attempts. |
| 8 | `one_page_success_rate` | One-page outputs divided by compile attempts that produced a PDF. |
| 9 | `ats_keyword_coverage` | Average required-keyword coverage across generated résumés. |
| 10 | `project_selection_relevance` | Average selected-project relevance score across generated résumés. |
| 11 | `user_edit_rate` | `user_json_edit` events divided by generated artifact count. |
| 12 | `time_to_generate_application_package` | Average duration of `full_application_package` events (ms). |
| 13 | `validation_warning_frequency` | Validation warnings divided by validation runs. |
| 14 | `latex_compile_error_frequency` | Compile errors divided by compile attempts. |
| 15 | `cross_document_consistency_score` | 100 minus the weighted mismatch rate across résumé and cover letter generation events. |

## Handling insufficient data

If the underlying rows do not exist (for example, no compile attempts yet), the metric is
returned with `value: null`, `available: false`, and a `warning`. Dashboards must display the
warning rather than substituting `0`. This keeps the metrics honest and avoids implying a
result that the data does not support.

## Determinism and database fidelity

Aggregation is deterministic: identical database state produces identical metric values.
Displayed values match the database query results exactly (a regression test compares each
metric summary count to the raw row count and recomputes the compile success rate from raw
rows).

## Local-only

These are local project reliability metrics. No metric is sent to any external service.
