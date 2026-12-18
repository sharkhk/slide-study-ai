"""
Guard: tick/cross marks (✓ ✔ ✅ / ✗ ✘ ❌) and ★ have no Helvetica or Symbol
glyph and no Unicode decomposition, so the PDF silently DROPPED them. A
comparison table "Mitochondria | ✓ | ✗" printed with empty cells, and
"✓ Correct / ✗ Wrong" lost its meaning. They now print as √ (the Symbol font's
tick-shaped radical), × and *, in English and Arabic PDFs alike, so the PDF
still never uses a font beyond Helvetica/Symbol/the Arabic font and never shows
a missing-glyph box.
"""
import io

from pypdf import PdfReader

import app as appmod


def _plain(markup):
    return markup.replace('<font face="Symbol">', "").replace("</font>", "")


def test_check_marks_get_a_stand_in_not_dropped():
    cases = {
        "✓ aerobic, ✗ anaerobic": "√ aerobic, × anaerobic",
        "✔ yes ✘ no": "√ yes × no",
        "✅ done ❌ missing": "√ done × missing",
        "★ key point": "* key point",
    }
    for src, want in cases.items():
        assert _plain(appmod._pdf_latin_markup(src)) == want, src


def _pdf_text(guide, lang):
    pdf = appmod.build_pdf(guide, lang).read()
    return "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def _guide(lang, bullet, table):
    return {"title": "Cells", "subtitle": "", "language": lang,
            "sections": [{"title": "Organelles", "bullets": [bullet], "table": table}],
            "flashcards": [], "mcqs": [], "keywords": [], "objectives": []}


def test_english_pdf_keeps_ticks_and_crosses_in_bullets_and_tables():
    table = {"headers": ["Feature", "Plant", "Animal"],
             "rows": [["Cell wall", "✓", "✗"], ["Centrioles", "❌", "✅"]]}
    txt = _pdf_text(_guide("en", "Chloroplasts ✓ only in plants", table), "en")
    assert "\u25a0" not in txt
    assert "√" in txt and "×" in txt, txt
    assert "Chloroplasts √ only in plants" in txt


def test_arabic_pdf_keeps_ticks_and_crosses():
    txt = _pdf_text(_guide("ar", "البلاستيدات ✓ في النبات فقط ✗ في الحيوان", None), "ar")
    assert "\u25a0" not in txt
    assert "√" in txt and "×" in txt, txt
