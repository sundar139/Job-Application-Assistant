from app.services.rendering.latex_escape import render_href


def test_href_url_integrity_regression() -> None:
    href = render_href("https://github.com/user/repo_name", "Repo")
    assert "https://github.com/user/repo_name" in href
    assert "\\_" not in href.split("{")[1]
