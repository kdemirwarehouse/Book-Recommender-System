"""Text normalisation shared by training and search."""

import html
import re
import unicodedata

_PARENTHESES = re.compile(r"\([^()]*\)")
_EDITION_NOTE = re.compile(r"\s*\((?:[^()\d]|\([^()\d]*\))*\)")
_SPACE_BEFORE_COLON = re.compile(r"\s+:")
_VOLUME = re.compile(r"\bvol(?:ume)?\.?\s*(\d+)", re.IGNORECASE)
_NON_WORD = re.compile(r"[^\w]+")
_SPACES = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Lowercase, strip accents and collapse punctuation: ``"Émile, Zola"`` -> ``"emile zola"``."""
    decomposed = unicodedata.normalize("NFKD", text.replace("ı", "i").replace("İ", "I"))
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return _NON_WORD.sub(" ", plain.casefold()).strip()


def clean_display(text: str) -> str:
    """Repair encoding, decode HTML entities and tidy whitespace for display."""
    return _SPACES.sub(" ", html.unescape(_repair_encoding(text))).strip()


def clean_title(title: str) -> str:
    """Drop edition notes such as ``(Paperback)`` but keep numbered ones such as ``(Book 2)``."""
    title = clean_display(title)
    return _SPACE_BEFORE_COLON.sub(":", _EDITION_NOTE.sub("", title)).strip() or title


def _repair_encoding(text: str) -> str:
    """Undo UTF-8 text that was once decoded as Latin-1: ``SÃ¼skind`` -> ``Süskind``."""
    try:
        return text.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return text


def _drop_parentheses(text: str) -> str:
    """Remove parentheses from the inside out, so nested ones disappear too."""
    while True:
        shorter = _PARENTHESES.sub(" ", text)
        if shorter == text:
            return text
        text = shorter


def work_key(title: str, author: str) -> str:
    """Key that groups editions of one work.

    Edition notes in parentheses are dropped, but volume numbers are kept so that
    different volumes of a series stay separate books.
    """
    title = clean_display(title)
    volume = _VOLUME.search(title)
    base = normalize(_drop_parentheses(title)) or normalize(title)
    if volume and f"vol {volume[1]}" not in base:
        base = f"{base} vol {volume[1]}"
    surname = (normalize(clean_display(author)).split() or [""])[-1]
    return f"{base}|{surname}"
