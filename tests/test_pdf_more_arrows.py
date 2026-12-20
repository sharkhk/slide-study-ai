"""
Guard: heavy arrows (➡ ➔ ➜ ➤ ⬅ ⬆ ⬇), diagonal arrows (↗ ↘), angle brackets
(⟨ ⟩), the midline ellipsis ⋯, heavy crosses (✕ ✖), checkboxes (☐ ☑ ☒),
the double bar ‖, the ratio colon ∶ and "defined as" ≔ have no Helvetica or
Symbol glyph and no useful Unicode decomposition, so the PDF silently DROPPED
them: "Input ➡ Output" printed as "Input  Output", "⟨ψ|φ⟩" as "ψ|φ",
"a₁ + ⋯ + aₙ" as "a1 +  + an", "‖v‖" as "v" and "x ≔ 5" as "x  5". They now
print as Symbol/WinAnsi stand-ins, in English and Arabic PDFs alike, never as
a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_more_symbols_get_a_stand_in_not_dropped():
    cases = {
        "Input ➡ Output": "Input → Output", "a ➔ b": "a → b",
        "a ➜ b": "a → b", "a ➤ b": "a → b", "a ⬅ b": "a ← b",
        "price ⬆": "price ↑", "price ⬇": "price ↓",
        "demand ↗": "demand ↑", "supply ↘": "supply ↓",
        "⟨ψ|φ⟩": "\u2329ψ|φ\u232a",
        "a1 + ⋯ + an": "a1 + … + an",
        "3 ✕ 4": "3 × 4", "3 ✖ 4": "3 × 4",
        "☐ todo": "[ ] todo", "☑ done": "[√] done", "☒ no": "[×] no",
        "‖v‖": "||v||", "1 ∶ 2": "1 : 2", "x ≔ 5": "x := 5",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Flow", "subtitle": "", "language": lang,
            "sections": [{"title": "Steps", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_heavy_arrow_and_norm():
    txt = _pdf_text(_guide("en", "Input ➡ Output, with ‖v‖ and x ≔ 5"), "en")
    assert "\u25a0" not in txt
    assert "→" in txt and "||v||" in txt and ":=" in txt, txt


def test_arabic_pdf_keeps_heavy_arrow():
    txt = _pdf_text(_guide("ar", "المدخلات ➡ المخرجات و ‖v‖"), "ar")
    assert "\u25a0" not in txt
    assert "→" in txt and "||" in txt, txt
