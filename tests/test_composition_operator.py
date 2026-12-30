"""
Guard: "◦" (U+25E6 WHITE BULLET) is how slides and the model often write
function composition: "f ◦ g", "(f ◦ g)(x) = f(g(x))". _debullet treated every
inline "◦" as a list separator and rewrote it to "; ", so the web guide, the .md
download and the PDF showed "(f; g)(x) = f(g(x))" - the operator was gone.
Between single-letter operands (or a bracket) it is now kept; elsewhere it is
still an inline separator, and a leading "◦" is still a list marker.
"""
import io

from pypdf import PdfReader

import app as appmod


def test_debullet_keeps_composition():
    assert appmod._debullet("f ◦ g") == "f ◦ g"
    assert appmod._debullet("(f ◦ g)(x) = f(g(x))") == "(f ◦ g)(x) = f(g(x))"
    assert appmod._debullet("h = f◦g◦k") == "h = f◦g◦k"
    assert appmod._debullet("(g ◦ f)(2) = 7") == "(g ◦ f)(2) = 7"


def test_debullet_still_separates_words_with_white_bullet():
    assert appmod._debullet("Mitochondria ◦ Ribosome") == "Mitochondria; Ribosome"
    assert appmod._debullet("Phase A ◦ Phase B") == "Phase A; Phase B"
    assert appmod._debullet("◦ first point") == "first point"
    assert appmod._debullet("one • two") == "one; two"


def test_pdf_keeps_composition():
    guide = {"title": "Functions", "subtitle": "", "language": "en",
             "sections": [{"title": "Composition", "bullets": ["(f ◦ g)(x) = f(g(x))"]}],
             "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}
    pdf = appmod.build_pdf(guide, "en").read()
    text = "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)
    assert "(f; g)" not in text, text
    assert "(f o g)(x)" in text, text
