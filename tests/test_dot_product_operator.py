"""
Guard: "∙" (U+2219 BULLET OPERATOR) is the dot-product / multiplication sign
("a ∙ b = |a||b| cos θ", "3 ∙ 4 = 12"). _debullet treated it as an inline list
bullet and rewrote it to "; ", so the web guide, the .md download and the PDF
all showed "a; b = |a||b| cos θ" - the operator was gone. On top of that the
PDF had no glyph for it and dropped it ("a  b"). It is now kept inline (still
stripped as a leading list marker) and printed in the PDF as the Symbol
font's dot operator "⋅".
"""
import io

from pypdf import PdfReader

import app as appmod


def test_debullet_keeps_inline_bullet_operator():
    assert appmod._debullet("a ∙ b = |a||b| cos θ") == "a ∙ b = |a||b| cos θ"
    assert appmod._debullet("3 ∙ 4 = 12") == "3 ∙ 4 = 12"


def test_debullet_still_strips_leading_bullet_operator():
    assert appmod._debullet("∙ first point") == "first point"
    # other inline bullet glyphs are still separators
    assert appmod._debullet("one • two") == "one; two"


def test_pdf_markup_keeps_bullet_operator():
    m = appmod._pdf_latin_markup("a ∙ b")
    plain = m.replace('<font face="Symbol">', "").replace("</font>", "")
    assert plain == "a ⋅ b", m


def _pdf_text(lang, bullet):
    guide = {"title": "Vectors", "subtitle": "", "language": lang,
             "sections": [{"title": "Dot product", "bullets": [bullet]}],
             "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def test_english_pdf_keeps_dot_product():
    txt = _pdf_text("en", "a ∙ b = |a||b| cos θ")
    assert "\u25a0" not in txt
    assert "a; b" not in txt and "a  b" not in txt, txt
    assert "⋅" in txt, txt


def test_arabic_pdf_keeps_dot_product():
    txt = _pdf_text("ar", "الضرب القياسي a ∙ b = |a||b| cos θ")
    assert "\u25a0" not in txt
    assert "a; b" not in txt, txt
    assert "⋅" in txt, txt
