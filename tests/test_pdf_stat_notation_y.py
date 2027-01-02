"""
Guard: the sample mean of y and the predicted value lost their mark in the PDF.
"y + U+0304" (ȳ) and "y + U+0302" (ŷ) DO have precomposed letters, so NFC made
them ȳ (U+0233) / ŷ (U+0177); Helvetica has neither, and the accent-stripping
fallback printed plain "y": "ŷ = b0 + b1x" (a regression line) printed as
"y = b0 + b1x", and "ȳ = 5.2" as "y = 5.2" - different quantities. "x̄" and
"p̂" already kept theirs (tests/test_pdf_stat_notation.py), so the same guide
showed x¯ next to a bare y. The PDF now draws them as "y¯" / "y^" (and Y¯ /
Y^), in English and Arabic PDFs. Other precomposed letters (ā in Māori,
ū in transliterated Arabic) are unchanged. No missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def test_latin_markup_keeps_y_bar_and_hat():
    assert appmod._pdf_latin_markup("y\u0304 = 5.2") == "y\u00af = 5.2"
    assert appmod._pdf_latin_markup("\u0233 = 5.2") == "y\u00af = 5.2"
    assert appmod._pdf_latin_markup("y\u0302 = b0 + b1x") == "y^ = b0 + b1x"
    assert appmod._pdf_latin_markup("\u0177 = 3") == "y^ = 3"
    assert appmod._pdf_latin_markup("\u0232 \u0176") == "Y\u00af Y^"


def test_other_precomposed_letters_unchanged():
    assert appmod._pdf_latin_markup("M\u0101ori") == "Maori"
    assert appmod._pdf_latin_markup("Qur\u2019\u0101n s\u016brah") == "Qur\u2019an surah"
    assert appmod._pdf_latin_markup("x\u0304 and p\u0302") == "x\u00af and p^"


def _pdf_text(lang, bullet):
    guide = {"title": "Stats", "subtitle": "", "language": lang,
             "sections": [{"title": "Regression", "bullets": [bullet]}],
             "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def test_english_pdf_keeps_y_notation():
    txt = _pdf_text("en", "The line y\u0302 = b0 + b1x passes through (x\u0304, y\u0304)")
    assert "\u25a0" not in txt
    assert "y^ = b0 + b1x" in txt and "(x\u00af, y\u00af)" in txt, txt


def test_arabic_pdf_keeps_y_notation():
    appmod._ensure_arabic_font()
    assert appmod._ar_pdf_text("\u0177") == "y^"
    assert appmod._ar_pdf_text("y\u0302") == "y^"
    assert appmod._ar_pdf_text("\u0233") == "y\u00af"
    txt = _pdf_text("ar", "خط الانحدار y\u0302 = b0 + b1x للعينة")
    assert "\u25a0" not in txt
    assert "y^ = b0 + b1x" in txt, txt
