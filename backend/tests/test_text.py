import pytest

from shelfmate.text import clean_display, clean_title, normalize, work_key


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("Émile, Zola!", "emile zola"), ("IŞIK Çağı", "isik cagi"), ("ılık", "ilik"), ("--", "")],
)
def test_normalize(raw: str, expected: str) -> None:
    assert normalize(raw) == expected


def test_clean_display_decodes_entities() -> None:
    assert clean_display(" Angels &amp;  Demons ") == "Angels & Demons"


def test_clean_display_repairs_encoding() -> None:
    assert clean_display("SÃ¼skind") == clean_display("Süskind") == "Süskind"


def test_clean_title_keeps_numbered_notes_only() -> None:
    assert clean_title("Emma (Classics (Paperback))") == "Emma"
    assert clean_title("The Hobbit : A Prelude (Book 2)") == "The Hobbit: A Prelude (Book 2)"
    assert clean_title("(Untitled)") == "(Untitled)"


def test_nested_edition_notes_do_not_split_a_work() -> None:
    assert work_key("Emma (Classics (Paperback))", "Austen") == work_key("Emma", "Austen")


def test_editions_share_a_key_but_volumes_do_not() -> None:
    assert work_key("Dune (Paperback)", "Frank Herbert") == work_key("DUNE", "F. Herbert")
    assert work_key("Saga (Vol. 1)", "B. Vaughan") != work_key("Saga (Vol. 2)", "B. Vaughan")


def test_title_made_of_parentheses_keeps_its_words() -> None:
    assert work_key("(Untitled)", "") == "untitled|"
