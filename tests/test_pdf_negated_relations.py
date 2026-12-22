"""
Guard: negated relations (≮ ≯ ≰ ≱ ∤ ∦ ∄ ∌ ≢ ≉ ⊈ ⊅ ⊬ ...) decompose to their
base sign + U+0338 (combining long solidus). Helvetica and Symbol have no glyph
for them, and the accent-stripping fallback removed the slash: "x ≮ y" printed
as "x < y" and "x ≯ y" as "x > y" - the OPPOSITE meaning - and the others were
silently dropped ("3 ∤ 7" → "3  7"). They now print as ¬ + the base sign, in
English and Arabic PDFs alike, never as the bare base sign and never as a
missing-glyph box. ≠ ∉ ⊄ keep their own Symbol-font glyphs.
"""
import io
import unicodedata as ud

from pypdf import PdfReader

import app as appmod

# Every math operator that is "base sign + U+0338".
NEGATED = [chr(c) for c in range(0x2200, 0x2300)
           if ud.normalize("NFD", chr(c))[1:] == "\u0338"]
KEEP_GLYPH = "≠∉⊄"


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_less_greater_are_not_inverted():
    assert _plain(appmod._pdf_latin_markup("x ≮ y")) == "x ¬< y"
    assert _plain(appmod._pdf_latin_markup("x ≯ y")) == "x ¬> y"
    assert _plain(appmod._pdf_latin_markup("x ≰ y")) == "x ¬≤ y"
    assert _plain(appmod._pdf_latin_markup("x ≱ y")) == "x ¬≥ y"
    assert _plain(appmod._pdf_latin_markup("3 ∤ 7")) == "3 ¬| 7"
    assert _plain(appmod._pdf_latin_markup("∄x")) == "¬∃x"
    assert _plain(appmod._pdf_latin_markup("A ⊈ B")) == "A ¬⊆ B"


def test_every_negated_relation_keeps_its_negation():
    assert len(NEGATED) > 30
    for ch in NEGATED:
        out = _plain(appmod._pdf_latin_markup("a " + ch + " b"))
        if ch in KEEP_GLYPH:
            assert out == "a " + ch + " b", ch
            continue
        mid = out[2:-2]
        assert mid.startswith("¬") and len(mid) >= 2, (ch, out)


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Maths", "subtitle": "", "language": lang,
            "sections": [{"title": "Order", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_negation():
    txt = _pdf_text(_guide("en", "If x ≮ y then 3 ∤ 7"), "en")
    assert "\u25a0" not in txt
    assert "x ¬< y" in txt and "3 ¬| 7" in txt, txt
    assert "x < y" not in txt, txt


def test_arabic_pdf_keeps_negation():
    txt = _pdf_text(_guide("ar", "إذا كان x ≮ y و x ≰ z"), "ar")
    assert "\u25a0" not in txt
    assert txt.count("¬") == 2, txt
