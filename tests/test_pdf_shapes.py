"""
Guard: geometric shapes and decorative bullets (● ○ ■ □ ▪ ▫ ◦ ◆ ◇ ❖ ▶ ◀ ► ◄
▲ ▼ △ ▽ ➢ ➣ ➥ ➨ ⇨ ⇦ ⇧ ⇩ ↩ ↪ ✦ ✧ ✱ ✳ ☆ ⋆) have no Helvetica or Symbol glyph and
no useful Unicode decomposition, so the PDF silently DROPPED them: "△ABC ≅ △DEF"
printed as "ABC ≅ DEF", "Revenue ▲ 5%, costs ▼ 2%" lost the direction, and
"● yes | ○ no" table cells came out empty. They now print as Symbol/WinAnsi
stand-ins (pypdf reads the Symbol Δ back as U+2206), in English and Arabic PDFs alike, never as a missing-glyph box (■).
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return (markup.replace('<font face="Symbol">', "").replace("</font>", "")
            .replace("&lt;", "<").replace("&gt;", ">"))


def test_shapes_get_a_stand_in_not_dropped():
    cases = {
        "△ABC ≅ △DEF": "ΔABC ≅ ΔDEF", "▽f": "∇f",
        "Revenue ▲ 5%, costs ▼ 2%": "Revenue ↑ 5%, costs ↓ 2%",
        "● yes ○ no": "• yes o no", "■ a ▪ b ◆ c ❖ d": "• a • b • c • d",
        "◦ sub": "o sub", "□ box ▫ x": "[ ] box [ ] x", "◇ x": "◊ x",
        "▶ next ► go ➢ a ➣ b ➥ c ➨ d ⇨ e": "→ next → go → a → b → c → d → e",
        "◀ back ◄ prev ⇦ x": "← back ← prev ← x", "⇧ up ⇩ down": "↑ up ↓ down",
        "↩ undo ↪ redo": "← undo → redo",
        "✦ a ✧ b ✱ c ✳ d ☆ e x⋆y": "* a * b * c * d * e x*y",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet):
    return {"title": "Shapes", "subtitle": "", "language": lang,
            "sections": [{"title": "Geometry", "bullets": [bullet]}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_triangle_and_trend_marks():
    txt = _pdf_text(_guide("en", "△ABC is congruent; sales ▲ 5%"), "en")
    assert "\u25a0" not in txt
    assert ("ΔABC" in txt or "\u2206ABC" in txt) and "↑" in txt, txt


def test_arabic_pdf_keeps_triangle_and_trend_marks():
    txt = _pdf_text(_guide("ar", "المثلث △ABC والمبيعات ▲ 5%"), "ar")
    assert "\u25a0" not in txt
    assert ("Δ" in txt or "\u2206" in txt) and "↑" in txt, txt
