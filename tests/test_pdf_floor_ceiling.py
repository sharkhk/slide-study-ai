"""
Guard: floor/ceiling brackets ⌊ ⌋ ⌈ ⌉ and the multiple integrals ∬ ∭ have no
Helvetica or Symbol glyph, so the PDF silently DROPPED them: "⌊2.7⌋ = 2"
printed as "2.7 = 2" (a false statement) and "∬ f dA" as " f dA". They now
print as WinAnsi/Symbol stand-ins - "|_2.7_| = 2", "|^2.1^| = 3", "∫∫ f dA" -
in English and Arabic PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_floor_ceiling_and_integrals_get_a_stand_in():
    cases = {
        "⌊2.7⌋ = 2": "|_2.7_| = 2", "⌈2.1⌉ = 3": "|^2.1^| = 3",
        "∬ f dA": "∫∫ f dA", "∭ f dV": "∫∫∫ f dV",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Maths", "subtitle": "", "language": lang,
            "sections": [{"title": "Rounding", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_floor_and_ceiling():
    txt = _pdf_text(_guide("en", "Here ⌊2.7⌋ = 2 and ⌈2.1⌉ = 3"), "en")
    assert "\u25a0" not in txt
    assert "|_2.7_| = 2" in txt and "|^2.1^| = 3" in txt, txt


def test_arabic_pdf_keeps_floor_and_ceiling():
    txt = _pdf_text(_guide("ar", "الجزء الصحيح ⌊2.7⌋ = 2"), "ar")
    assert "\u25a0" not in txt
    assert "2.7" in txt and txt.count("|") == 2 and "_" in txt, txt
