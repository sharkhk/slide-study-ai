"""
Guard: Greek letters with a tonos or dialytika (ά έ ή ί ό ύ ώ ϊ ϋ ΐ ΰ, Ά Έ Ώ, and
polytonic ἀ ἐ ...) are not in Helvetica or the Symbol font, and their NFKC form
keeps the accent, so the PDF silently DROPPED them: an etymology line like
"from Greek λόγος (word)" printed as "λγος", "ψυχή" as "ψυχ". They now print as
the plain Symbol-font letter (λόγος -> λογος), in English and Arabic PDFs alike,
never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_accented_greek_keeps_its_letters():
    cases = {
        "λόγος": "λογος", "βίος": "βιος", "ψυχή": "ψυχη", "ἀρχή": "αρχη",
        "Ώ": "Ω", "Άλφα": "Αλφα", "ΐ": "ι", "ϋ": "υ", "ἕν": "εν",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def test_latin_accents_unchanged():
    assert _plain(appmod._pdf_latin_markup("café ā")) == "café a"


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Biology", "subtitle": "", "language": lang,
            "sections": [{"title": "Etymology", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_accented_greek():
    txt = _pdf_text(_guide("en", "Biology comes from Greek βίος (life) and λόγος (study)"), "en")
    assert "\u25a0" not in txt
    assert "λγος" not in txt and "βος" not in txt, txt
    assert "λογος" in txt and "βιος" in txt, txt


def test_arabic_pdf_keeps_accented_greek():
    txt = _pdf_text(_guide("ar", "كلمة علم الأحياء من اليونانية βίος و λόγος"), "ar")
    assert "\u25a0" not in txt
    assert "λογος" in txt.replace("\n", "") or "ςογλ" in txt, txt
