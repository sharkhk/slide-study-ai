"""
Guard: ≺ ≻ ≼ ≽ (precedes/succeeds), ≍ ≐, ∎ (end of proof), ∱, ⚠ (warning),
☞ ☛ (pointing hands), ⤴ ⤵, ↺ ↻ (rotation direction) and ⇝ have no Helvetica
or Symbol glyph and no useful Unicode decomposition, so the PDF silently
DROPPED them: "a ≺ b" printed as "a  b", "⚠ Common mistake" lost its warning,
"rotates ↻" lost its direction. They now print as Symbol/WinAnsi stand-ins,
in English and Arabic PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_order_and_warning_symbols_get_a_stand_in():
    cases = {
        "a ≺ b": "a -< b", "a ≻ b": "a >- b", "a ≼ b": "a -<= b", "a ≽ b": "a >-= b",
        "f ≍ g": "f ~ g", "x ≐ y": "x .= y", "so x = 1 ∎": "so x = 1 Q.E.D.",
        "∱ f": "∫ f", "⚠ Common mistake": "! Common mistake",
        "☞ Note": "→ Note", "☛ Note": "→ Note", "price ⤴": "price ↑", "price ⤵": "price ↓",
        "turns ↺": "turns (anticlockwise)", "turns ↻": "turns (clockwise)", "a ⇝ b": "a ~> b",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Maths", "subtitle": "", "language": lang,
            "sections": [{"title": "Orders", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_order_and_warning_symbols():
    txt = _pdf_text(_guide("en", "⚠ if a ≺ b then the wheel turns ↻"), "en")
    assert "\u25a0" not in txt
    assert "! if a -< b" in txt and "(clockwise)" in txt, txt


def test_arabic_pdf_keeps_warning_symbol():
    txt = _pdf_text(_guide("ar", "⚠ خطأ شائع: a ≺ b"), "ar")
    assert "\u25a0" not in txt
    assert "!" in txt and "-<" in txt, txt
