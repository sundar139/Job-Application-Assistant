import re

SAFE_SYNONYM_GROUPS = [
    {"llm", "large language model", "large language models"},
    {"rag", "retrieval augmented generation", "retrieval-augmented generation"},
    {"ml", "machine learning"},
    {"nlp", "natural language processing"},
    {"bi", "business intelligence"},
]


def normalize_for_match(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[\s_]+", " ", value)
    value = value.replace("-", " ")
    return value


def canonical_term(value: str) -> str:
    normalized = normalize_for_match(value)
    for group in SAFE_SYNONYM_GROUPS:
        if normalized in group:
            return sorted(group)[0]
    return normalized


def term_variants(value: str) -> set[str]:
    normalized = normalize_for_match(value)
    for group in SAFE_SYNONYM_GROUPS:
        if normalized in group:
            return set(group)
    return {normalized}


def terms_match(left: str, right: str) -> bool:
    return canonical_term(left) == canonical_term(right)


def text_contains_term(text: str, term: str) -> bool:
    normalized_text = normalize_for_match(text)
    for variant in term_variants(term):
        if variant in normalized_text:
            return True
    return False
