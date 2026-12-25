
import re


PIECE = re.compile(
    r"""'(?:''|\\.|[^'\\])*'|"(?:\"\"|\\.|[^"\\])*"|\x60(?:\x60\x60|[^\x60])*\x60"""
    r"""|[A-Za-z_][A-Za-z_0-9]*|\d+(?:\.\d+)?|\s+|."""
)


def tokenize(sql):
    """Return a list of (text, start, end). End is exclusive."""
    tokens = []

    for match in PIECE.finditer(sql):
        text = match.group()
        start = match.start()

        if sql.startswith(("--", "/*", "#"), start):
            raise ValueError("SQL comments are not supported yet")
        if text in {"'", '"', "\x60"}:
            raise ValueError("Unclosed quote")

        if not text.isspace():
            tokens.append((text, start, match.end()))

    return tokens
