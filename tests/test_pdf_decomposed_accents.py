"""
Guard: text in decomposed form (NFD - a letter followed by a combining accent,
as macOS and many PDF/slide extractors produce it: "Mu\u0308ller", "cafe\u0301")
lost its accent in the PDF: the combining mark has no Helvetica glyph and was
dropped, so "Müller" printed as "Muller", "café" as "cafe", "año" as "ano".
The web guide and the .md download were fine. WinAnsi has the composed
letters, so the PDF now composes them (NFC) before choosing glyphs, in English
and Arabic PDFs. No missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def test_latin_markup_composes_accents():
    assert appmod._pdf_latin_markup("Mu\u0308ller") == "Müller"
    assert appmod._pdf_latin_markup("cafe\u0301") == "café"
    assert appmod._pdf_latin_markup("an\u0303o") == "año"
    # already-composed text is unchanged
    assert appmod._pdf_latin_markup("Müller café") == "Müller café"


def _pdf_text(lang, bullet):
    guide = {"title": "Names", "subtitle": "", "language": lang,
             "sections": [{"title": "People", "bullets": [bullet]}],
             "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def test_english_pdf_keeps_decomposed_accents():
    txt = _pdf_text("en", "Mu\u0308ller and the cafe\u0301 in an\u0303o 1900")
    assert "\u25a0" not in txt
    assert "Müller" in txt and "café" in txt and "año" in txt, txt


def test_arabic_pdf_keeps_decomposed_accents():
    appmod._ensure_arabic_font()
    assert appmod._ar_pdf_text("Mu\u0308ller") == "Müller"
    assert appmod._ar_pdf_text("cafe\u0301") == "café"
    txt = _pdf_text("ar", "تجربة Mu\u0308ller في cafe\u0301")
    assert "\u25a0" not in txt
    assert "Müller" in txt and "café" in txt, txt
