"""
Guard: the slanted inequalities ⩽ ⩾ (the usual form in French/Arab-curriculum
maths), ≲ ≳, proper subsets ⊊ ⊋, the cross product ⨯, cube/fourth roots ∛ ∜,
"defined as" ≝ ≜ and the logic signs ⊢ ⊨ ⊤ have no Helvetica or Symbol glyph and
no useful Unicode decomposition, so the PDF silently DROPPED them: "0 ⩽ x ⩽ 1"
printed as "0  x  1", "∛27 = 3" as "27 = 3" and "a ⨯ b" as "a  b". They now
print as Symbol/WinAnsi stand-ins, in English and Arabic PDFs alike, never as a
missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("<super>", "^").replace("</super>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_relations_get_a_stand_in_not_dropped():
    cases = {
        "0 ⩽ x ⩽ 1": "0 ≤ x ≤ 1", "y ⩾ 2": "y ≥ 2",
        "x ≲ 1": "x <~ 1", "x ≳ 1": "x >~ 1",
        "A ⊊ B": "A ⊂ B", "B ⊋ A": "B ⊃ A", "a ⨯ b": "a × b",
        "∛27 = 3": "³√27 = 3", "∜16 = 2": "^4√16 = 2",
        "f ≝ g": "f := g", "f ≜ g": "f := g",
        "Γ ⊢ p": "Γ |- p", "M ⊨ p": "M |= p", "⊤": "T",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Maths", "subtitle": "", "language": lang,
            "sections": [{"title": "Bounds", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_slanted_inequalities():
    txt = _pdf_text(_guide("en", "For 0 ⩽ x ⩽ 1 and ∛27 = 3"), "en")
    assert "\u25a0" not in txt
    assert "≤ x ≤" in txt and "√27" in txt, txt


def test_arabic_pdf_keeps_slanted_inequalities():
    txt = _pdf_text(_guide("ar", "عندما 0 ⩽ x ⩾ 1"), "ar")
    assert "\u25a0" not in txt
    # RTL bidi may mirror ≤/≥ (as it does for a plain ≤); both signs must survive.
    assert sum(txt.count(c) for c in "≤≥") == 2, txt
