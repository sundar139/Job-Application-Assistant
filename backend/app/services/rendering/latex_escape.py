from urllib.parse import quote


def escape_latex_text(value: str) -> str:
    replacements = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "\\": r"\textbackslash{}",
    }
    return "".join(replacements.get(char, char) for char in value)


def escape_latex_url(value: str) -> str:
    return quote(value, safe=":/#?&=@[]!$'()*+,;%-._~")


def render_href(url: str, label: str) -> str:
    return f"\\\\href{{{escape_latex_url(url)}}}{{{escape_latex_text(label)}}}"
