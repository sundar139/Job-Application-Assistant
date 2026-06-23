from app.services.scoring.text_matcher import terms_match


def test_exact_match_works() -> None:
    assert terms_match("Python", "Python")


def test_case_insensitive_match_works() -> None:
    assert terms_match("python", "PYTHON")


def test_safe_synonym_match_works() -> None:
    assert terms_match("RAG", "Retrieval Augmented Generation")


def test_unsupported_skill_remains_unmatched() -> None:
    assert not terms_match("Kubernetes", "Python")
