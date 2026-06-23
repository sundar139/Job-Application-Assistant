# LaTeX Template Rules

## Canonical Template Rule
- Resume and cover letter rendering must use canonical templates in `templates/latex/`.
- Renderer may replace placeholders only.
- Renderer must not rewrite document class, package set, macro style, spacing system, or visual style.

## Placeholder Policy
- Placeholder templates define all injectable fields.
- Missing placeholder values must produce structured validation errors.
- Unreplaced placeholders after injection must produce structured validation errors.

## Escaping Policy
Body text escaping rules:
- `&` -> `\\&`
- `%` -> `\\%`
- `$` -> `\\$`
- `#` -> `\\#`
- `_` -> `\\_`
- `{` -> `\\{`
- `}` -> `\\}`
- `~` -> `\\textasciitilde{}`
- `^` -> `\\textasciicircum{}`
- `\\` -> `\\textbackslash{}`

URL handling:
- URL values in `\\href{}` must not be escaped as body text.
- URL sanitation is performed with URL-safe quoting only.

## One-Page Enforcement Rule
Allowed deterministic compaction order:
1. shorten bullets
2. shorten tech stacks
3. remove optional summary
4. reduce cover letter paragraph length
5. compact content
6. emit warnings

Disallowed:
- random font shrinking
- style mutation
- warning suppression
