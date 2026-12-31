"""
Guard: statistics notation written with a combining mark lost the mark in the
PDF. "x̄" (x + U+0304, the sample mean) has no precomposed letter, so neither
NFC nor Helvetica could draw it and the bar was dropped: "x̄ = 5.2" printed as
"x = 5.2" - a different quantity. Likewise "p̂" (sample proportion) printed as
"p" and "β̂" as "β". The web guide and the .md download were fine.
The PDF now draws a combining macron/overline as "¯" and a combining
circumflex as "^" after the letter ("x¯", "p^"), in English and Arabic PDFs.
Precomposed accented letters (ā in Māori, ŷ in Welsh) are unchanged, and
decomposed accents that compose (ü, é) still compose. No missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def test_latin_markup_keeps_bar_and_hat():
    assert appmod._pdf_latin_markup("x\u0304 = 5.2") == "x\u00af = 5.2"
    assert appmod._pdf_latin_markup("x\u0305") == "x\u00af"
    assert appmod._pdf_latin_markup("p\u0302 = 0.4") == "p^ = 0.4"
    assert appmod._pdf_latin_markup("\u03b2\u0302") == '<font face="Symbol">\u03b2</font>^'


def test_real_words_unchanged():
    # precomposed letters keep the existing fallback; composable accents compose
    assert appmod._pdf_latin_markup("M\u0101ori") == "Maori"
    assert appmod._pdf_latin_markup("Mu\u0308ller") == "Müller"
    assert appmod._pdf_latin_markup("e\u0302tre") == "être"


def _pdf_text(lang, bullet):
    guide = {"title": "Stats", "subtitle": "", "language": lang,
             "sections": [{"title": "Estimators", "bullets": [bullet]}],
             "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def test_english_pdf_keeps_stat_notation():
    txt = _pdf_text("en", "The sample mean x\u0304 = 5.2 and p\u0302 = 0.4")
    assert "\u25a0" not in txt
    assert "x\u00af = 5.2" in txt and "p^ = 0.4" in txt, txt


def test_arabic_pdf_keeps_stat_notation():
    appmod._ensure_arabic_font()
    assert appmod._ar_pdf_text("x\u0304") == "x\u00af"
    assert appmod._ar_pdf_text("p\u0302") == "p^"
    assert appmod._ar_pdf_text("Mu\u0308ller") == "Müller"
    txt = _pdf_text("ar", "المتوسط x\u0304 = 5.2 والنسبة p\u0302 = 0.4 للعينة")
    assert "\u25a0" not in txt
    assert "x\u00af = 5.2" in txt and "p^ = 0.4" in txt, txt
