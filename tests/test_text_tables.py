"""23.12: savol matniga yozilgan jadval haqiqiy jadval bo'lib chiqadi (services/text_tables.py)."""
import pytest

from app.services.text_tables import html, parts

KURS = ("Quyidagi 'kurs' jadvali mavjud: | id | fan | narx | | 1 | Matematika | 100000 | | 2 | Fizika | 150000 | "
        "SELECT COUNT(*) FROM kurs WHERE fan LIKE '%a%'; Sonni yozing.")


def test_one_line_markdown_table_stays_in_place():
    before, table, after = parts(KURS)
    assert before == "Quyidagi 'kurs' jadvali mavjud:"
    assert table["head"] == ["id", "fan", "narx"] and table["rows"][1] == ["2", "Fizika", "150000"]
    assert after.startswith("SELECT COUNT(*)") and after.endswith("Sonni yozing.")


@pytest.mark.parametrize("text, head, first, n", [
    ("Jadval:\n| a | b |\n|---|:-:|\n| 1 |  |\n| 2 | 3 |\nSavol?", ["a", "b"], ["1", ""], 2),
    ("Jadval:\r\n| a | b |\r\n| 1 | 2 |\r\nSavol?", ["a", "b"], ["1", "2"], 1),
    ("F uchun rostlik jadvali: A=0 B=1 → F=1; A = 1, B = 1 → F = 0. Qaysi?", ["A", "B", "F"], ["0", "1", "1"], 2),
    ("Jadval bo‘lagi: 1 0 0 → F=1; 0 1 1 → F=0. 1-ustun?", ["1", "2", "3", "F"], ["1", "0", "0", "1"], 2),
    ("Jadval classes(class_id, name, teacher_id): 1 9-A, 1; 2 9-B, NULL. Natija?", ["class_id", "name", "teacher_id"], ["1", "9-A", "1"], 2),
    ("Jadval ishchi(id, bolim, maosh): (1, A, 5), (2, B, 7). SELECT 1;", ["id", "bolim", "maosh"], ["1", "A", "5"], 2),
    ("Vaznli jadval (yo‘llar uzunligi, km): A–B: 4; A–C: 2; B–C: 1. A dan C ga?", ["", "A", "B", "C"], ["A", "", "4", "2"], 3),
])
def test_other_written_tables(text, head, first, n):
    table = next(p for p in parts(text) if isinstance(p, dict))
    assert (table["head"], table["rows"][0], len(table["rows"])) == (head, first, n)
    assert "?" in parts(text)[-1] or "SELECT" in parts(text)[-1]


def test_two_tables_in_one_text():
    t = parts("Jadval a(id, ism, x): 1 Ali, 5; 2 Vali, 6. Jadval b(id, y): 1 5; 2 6. Nechta?")
    assert [p["head"] for p in t if isinstance(p, dict)] == [["id", "ism", "x"], ["id", "y"]]


@pytest.mark.parametrize("text", [
    "print(6 | 11) = ?", "1) A & B  2) A | B | C  3) A | B  4) A & B & C", "A=1, B=0, C=1. (A → B) ∨ C qiymati?",
    "s = 0\nfor i in range(1, 5): s += i\nprint(s) natijasi?", "Vaznli graf: A–B: 4; A–C: 1; C–B: 2. Qaysi?",
    "Jadval t(id, a, b): 1 Ali, 5; 2 Vali, 6, 7. Ustunlar soni har xil", "", None])
def test_other_texts_are_untouched(text):
    assert parts(text) == [text or ""]


def test_everything_is_escaped():
    out = html("Jadval: | a | <b> | | <script>x</script> | <img src=x> |")
    assert "<table" in out and "<script" not in out and "<img" not in out and "&lt;b&gt;" in out
