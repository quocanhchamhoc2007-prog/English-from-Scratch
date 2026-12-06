import html
import re


_TAG_RE = re.compile(r"<[^>]+>")


def sanitize_text(value: str) -> str:
    """Strip HTML tags and escape special characters to prevent stored XSS."""
    if not value:
        return ""
    stripped = _TAG_RE.sub("", value)
    return html.escape(stripped.strip(), quote=True)


def normalize_answer(value: str) -> str:
    """Normalize user answer for case-insensitive, whitespace-trimmed comparison."""
    return " ".join(value.strip().lower().split())
