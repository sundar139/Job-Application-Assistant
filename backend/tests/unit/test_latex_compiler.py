from pathlib import Path

from app.services.rendering.latex_compiler import (
    build_compile_command,
    compile_tex_to_pdf,
)


def test_compiler_command_is_built_safely() -> None:
    command = build_compile_command("pdflatex", Path("resume.tex"))
    assert command[0] == "pdflatex"
    assert "-interaction=nonstopmode" in command


def test_missing_compiler_returns_structured_error(tmp_path: Path) -> None:
    result = compile_tex_to_pdf(
        r"\documentclass{article}",
        output_dir=tmp_path,
        filename_stem="resume",
    )
    if result.compiler is None:
        assert result.success is False
        assert any(error.code == "missing_compiler" for error in result.errors)


def test_mock_success_or_missing_compiler_does_not_crash(tmp_path: Path) -> None:
    result = compile_tex_to_pdf(
        r"\documentclass{article}\begin{document}ok\end{document}",
        output_dir=tmp_path,
        filename_stem="ok",
    )
    assert isinstance(result.success, bool)
