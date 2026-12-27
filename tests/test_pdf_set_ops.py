"""
Guard: ⋂ ⋃ (n-ary intersection/union), ∖ (set minus), ∕ (division slash) and
≦ ≧ (the ≤ ≥ variants common in Japanese/Korean slides) have no Helvetica or
Symbol glyph and no useful Unicode decomposition, so the PDF silently DROPPED
them: "A ∖ B" printed as "A  B", "x ≦ 5" as "x  5" (no longer an inequality),
"⋃ Aᵢ" as " Ai". They now print as Symbol/ASCII stand-ins, in English and
Arabic PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_set_ops_get_a_stand_in():
    cases = {
        "A ∖ B": "A \\ B", "⋂ A": "∩ A", "⋃ A": "∪ A", "1∕2": "1/2",
        "x ≦ 5": "x ≤ 5", "y ≧ 0": "y ≥ 0",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Sets", "subtitle": "", "language": lang,
            "sections": [{"title": "Operations", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_set_minus_and_inequality():
    txt = _pdf_text(_guide("en", "A ∖ B removes B, and x ≦ 5 bounds x"), "en")
    assert "\u25a0" not in txt
    assert "A  B" not in txt and "x  5" not in txt, txt
    assert "\\" in txt and "≤" in txt, txt


def test_arabic_pdf_keeps_set_minus_and_inequality():
    txt = _pdf_text(_guide("ar", "الفرق A ∖ B والمتباينة x ≦ 5"), "ar")
    assert "\u25a0" not in txt
    assert "\\" in txt and "≤" in txt, txt
