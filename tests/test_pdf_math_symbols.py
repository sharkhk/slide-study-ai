"""
Guard: ∵ ⟂ ∡ ≃ ∮ ∯ ∰ ⊙ ⊖ ⊻ ⋮ ⋱ ⦁ and the emoji operators ➕ ➖ ➗ have no
Helvetica or Symbol glyph and no useful Unicode decomposition, so the PDF
silently DROPPED them: "AB ⟂ CD" printed as "AB  CD", "∮ E·dA = Q/ε₀" (Gauss's
law) lost its integral, "∵ x > 0" lost its "because", and "6 ➗ 2 = 3" printed
as "6  2 = 3". They now print as Symbol/WinAnsi stand-ins, in English and
Arabic PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_math_symbols_get_a_stand_in():
    cases = {
        "AB ⟂ CD": "AB ⊥ CD", "∡ABC": "∠ABC", "∵ x > 0": "because x > 0",
        "f ≃ g": "f ~= g", "∮ E dA": "∫ E dA", "∯ B dA": "∫∫ B dA",
        "∰ f dV": "∫∫∫ f dV", "a ⊙ b": "a (·) b", "a ⊖ b": "a (-) b",
        "p ⊻ q": "p ⊕ q", "a ⋮ b": "a : b", "a ⋱ b": "a ... b", "⦁ item": "• item",
        "2 ➕ 3": "2 + 3", "5 ➖ 1": "5 - 1", "6 ➗ 2": "6 ÷ 2",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Maths", "subtitle": "", "language": lang,
            "sections": [{"title": "Geometry", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_math_symbols():
    txt = _pdf_text(_guide("en", "AB ⟂ CD and 6 ➗ 2 = 3 and ∮ E dA"), "en")
    assert "\u25a0" not in txt
    assert "⊥" in txt and "6 ÷ 2 = 3" in txt and "∫ E dA" in txt, txt


def test_arabic_pdf_keeps_math_symbols():
    txt = _pdf_text(_guide("ar", "المستقيم AB ⟂ CD"), "ar")
    assert "\u25a0" not in txt
    assert "⊥" in txt, txt
