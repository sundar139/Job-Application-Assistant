"""Validation helpers that enforce manual-only networking behavior.

The networking feature must never scrape, automate, or call LinkedIn. These
helpers verify that generated output stays within manual-search guidance.
"""

from app.models.networking import LinkedinQuery, NetworkingStrategy

REQUIRED_QUERY_MARKER = "site:linkedin.com/in"

# Tokens that would indicate automation, scraping, or live HTTP access.
FORBIDDEN_RUNTIME_TOKENS = (
    "http://",
    "https://",
    "requests.get",
    "requests.post",
    "httpx.",
    "urllib.request",
    "selenium",
    "playwright",
    "webdriver",
)


def validate_linkedin_queries(queries: list[LinkedinQuery]) -> list[str]:
    warnings: list[str] = []
    for item in queries:
        if REQUIRED_QUERY_MARKER not in item.query:
            warnings.append(f"Query missing manual search marker: {item.query}")
        lowered = item.query.lower()
        for token in FORBIDDEN_RUNTIME_TOKENS:
            if token in lowered:
                warnings.append(f"Query contains forbidden token '{token}': {item.query}")
    return warnings


def validate_networking_strategy(strategy: NetworkingStrategy) -> list[str]:
    warnings = validate_linkedin_queries(strategy.search_queries)
    if not strategy.warnings:
        warnings.append("Networking strategy must include manual-only warnings.")
    return warnings
