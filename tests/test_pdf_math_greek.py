"""
Guard: Greek letters from Unicode's maths alphabets (𝛼 𝛽 𝜃 𝜋 𝜆 𝜇 𝜎 𝛥 ...) and the
lunate epsilon ϵ (what LaTeX's \\epsilon gives) have no Helvetica or Symbol
glyph, and the fallback kept only WinAnsi characters, so the PDF silently
DROPPED them: "∀ϵ > 0" printed as "∀ > 0" and "𝜃 = 𝜋/2" as " = /2". They fold
(NFKC) to plain Greek, which the Symbol font draws - in English and Arabic
PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_math_greek_letters_print_as_greek():
    cases = {
        "∀ϵ > 0": "∀ε > 0", "𝜃 = 𝜋/2": "θ = π/2", "𝛼 + 𝛽": "α + β",
        "𝜆𝜇𝜎𝜔": "λμσω", "𝛥x": "Δx", "𝝅r²": "πr²",
    }
    for src, want in cases.items():
        m = appmod._pdf_latin_markup(src)
        assert _plain(m) == want, (src, m)
    assert '<font face="Symbol">θ</font>' in appmod._pdf_latin_markup("𝜃")


def test_math_latin_and_digits_unchanged():
    # already handled by the WinAnsi fallback; must stay plain Helvetica
    assert appmod._pdf_latin_markup("𝑥 + 𝟏") == "x + 1"


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Maths", "subtitle": "", "language": lang,
            "sections": [{"title": "Limits", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_math_greek():
    txt = _pdf_text(_guide("en", "For every ϵ > 0 and angle 𝜃 = 𝜋/2"), "en")
    assert "\u25a0" not in txt
    assert "ε > 0" in txt and "θ" in txt and "π/2" in txt, txt


def test_arabic_pdf_keeps_math_greek():
    txt = _pdf_text(_guide("ar", "لكل ϵ > 0 والزاوية 𝜃"), "ar")
    assert "\u25a0" not in txt
    assert "ε" in txt and "θ" in txt, txt
