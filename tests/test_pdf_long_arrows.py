"""
Guard: long arrows (⟹ ⟸ ⟺ ⟶ ⟵ ⟷), the maps-to arrow ↦, much-less/greater
(≪ ≫) and the composition ring ∘ have no Helvetica or Symbol glyph and no
useful Unicode decomposition, so the PDF silently DROPPED them: "A ⟹ B"
printed as "A  B", "f: x ↦ x²" as "f: x  x²", "a ≪ b" as "a  b" and "g∘f" as
"gf". They now print as the Symbol font's ⇒ ⇐ ⇔ → ← ↔, as "<<"/">>", and as
"°", in English and Arabic PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_long_arrows_and_much_less_get_a_stand_in_not_dropped():
    cases = {
        "A ⟹ B": "A ⇒ B", "A ⟸ B": "A ⇐ B", "A ⟺ B": "A ⇔ B",
        "x ⟶ y": "x → y", "x ⟵ y": "x ← y", "x ⟷ y": "x ↔ y",
        "f: x ↦ x²": "f: x → x²",
        "a ≪ b": "a << b", "a ≫ b": "a >> b",
        "g∘f": "g°f",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Logic", "subtitle": "", "language": lang,
            "sections": [{"title": "Rules", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_implication_and_maps_to():
    txt = _pdf_text(_guide("en", "p ⟹ q, and f: x ↦ 2x, with ε ≪ 1"), "en")
    assert "\u25a0" not in txt
    assert "⇒" in txt and "→" in txt and "<<" in txt, txt


def test_arabic_pdf_keeps_implication():
    txt = _pdf_text(_guide("ar", "إذا كان p ⟹ q فإن x ⟶ y"), "ar")
    assert "\u25a0" not in txt
    assert "⇒" in txt and "→" in txt, txt
