"""
Guard: ‴ (triple prime: third derivative, f‴(x)), ⌀ (diameter), ‱ (per ten
thousand), ℧ (mho), ₸ (tenge) and ❗ ❓ have no Helvetica or Symbol glyph and no
useful Unicode decomposition, so the PDF silently DROPPED them: "f‴(x)" printed
as "f(x)" (the function, not its third derivative), "⌀ 10 mm" as " 10 mm",
"5 ‱" as "5 ". They now print as Symbol/WinAnsi stand-ins, in English and
Arabic PDFs alike, never as a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_prime_diameter_and_friends_get_a_stand_in():
    cases = {
        "f‴(x)": "f′′′(x)", "⌀ 10 mm": "Ø 10 mm", "5 ‱": "5 /10000",
        "2 ℧": "2 mho", "100 ₸": "100 KZT", "❗ Key point": "! Key point",
        "❓ Why": "? Why",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Calculus", "subtitle": "", "language": lang,
            "sections": [{"title": "Derivatives", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_third_derivative_and_diameter():
    txt = _pdf_text(_guide("en", "If f‴(x) > 0 then the pipe ⌀ is 10 mm"), "en")
    assert "\u25a0" not in txt
    assert "f(x)" not in txt, txt
    assert "Ø" in txt, txt


def test_arabic_pdf_keeps_third_derivative():
    txt = _pdf_text(_guide("ar", "المشتقة الثالثة f‴(x) والقطر ⌀"), "ar")
    assert "\u25a0" not in txt
    assert "f(x)" not in txt, txt
    assert "Ø" in txt, txt
