"""Regression guard: the networking feature must never scrape or automate LinkedIn.

This test statically scans the networking service source for any token that would
indicate an HTTP request, browser automation, or scraping. Manual search strings
(``site:linkedin.com/in ...``) are allowed; live access is not.
"""

from pathlib import Path

from app.models.networking import NetworkingGenerationRequest
from app.services.networking.networking_strategy_generator import (
    generate_networking_strategy,
)

NETWORKING_DIR = (
    Path(__file__).resolve().parents[2] / "app" / "services" / "networking"
)

FORBIDDEN_TOKENS = (
    "import requests",
    "import httpx",
    "httpx.",
    "requests.get",
    "requests.post",
    "urllib.request",
    "urlopen",
    "selenium",
    "playwright",
    "webdriver",
    "http://linkedin",
    "https://linkedin",
    "https://www.linkedin",
    "api.linkedin.com",
)


def test_networking_source_has_no_automation_tokens() -> None:
    offenders: list[str] = []
    for path in NETWORKING_DIR.glob("*.py"):
        text = path.read_text(encoding="utf-8").lower()
        for token in FORBIDDEN_TOKENS:
            if token in text:
                offenders.append(f"{path.name}: {token}")
    assert offenders == [], f"Forbidden automation tokens found: {offenders}"


def test_generated_queries_are_manual_strings_only() -> None:
    strategy = generate_networking_strategy(
        NetworkingGenerationRequest(
            company_name="Pond & Company",
            job_title="AI Engineer",
            role_keywords=["Machine Learning Engineer"],
            has_ksu_education=True,
        )
    )
    assert strategy.search_queries
    for item in strategy.search_queries:
        assert isinstance(item.query, str)
        assert "site:linkedin.com/in" in item.query
        lowered = item.query.lower()
        assert "http://" not in lowered
        assert "https://" not in lowered
