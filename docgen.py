"""DOCX va PPTX fayllarini yaratish."""
import re
from datetime import datetime
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt as PptxPt

from i18n import DOC_LABELS

LABELS = {
    "uz": {
        "contents": "MUNDARIJA",
        "intro": "KIRISH",
        "conclusion": "XULOSA",
        "sources": "FOYDALANILGAN ADABIYOTLAR",
        "topic": "Mavzu:",
        "prepared": "Bajardi:",
        "group": "Guruh:",
        "supervisor": "Tekshirdi:",
    },
    "ru": {
        "contents": "СОДЕРЖАНИЕ",
        "intro": "ВВЕДЕНИЕ",
        "conclusion": "ЗАКЛЮЧЕНИЕ",
        "sources": "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
        "topic": "Тема:",
        "prepared": "Выполнил:",
        "group": "Группа:",
        "supervisor": "Проверил:",
    },
    "en": {
        "contents": "CONTENTS",
        "intro": "INTRODUCTION",
        "conclusion": "CONCLUSION",
        "sources": "REFERENCES",
        "topic": "Topic:",
        "prepared": "Prepared by:",
        "group": "Group:",
        "supervisor": "Supervisor:",
    },
}


def _labels(lang: str) -> dict:
    return LABELS.get(lang, LABELS["uz"])


def slugify(text: str, fallback: str = "document") -> str:
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip()
    text = re.sub(r"[\s_-]+", "_", text)
    return (text[:60].strip("_") or fallback)


# ---------------------------------------------------------------------------
# DOCX
# ---------------------------------------------------------------------------

def _set_run_font(run, size: int = 14, bold: bool = False, color: RGBColor | None = None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), "Times New Roman")
    if color is not None:
        run.font.color.rgb = color


def _para(
    doc,
    text: str = "",
    *,
    size: int = 14,
    bold: bool = False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    indent: float = 1.25,
    before: int = 0,
    after: int = 0,
    line: float = 1.5,
    keep_with_next: bool = False,
):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(indent)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep_with_next
    run = p.add_run(text)
    _set_run_font(run, size=size, bold=bold)
    return p


def _heading(doc, text: str, size: int = 14, before: int = 14, after: int = 8):
    return _para(
        doc,
        text,
        size=size,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        indent=0,
        before=before,
        after=after,
        line=1.5,
        keep_with_next=True,
    )


def _add_page_numbers(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()

    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")

    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    _set_run_font(run, size=11)


def build_docx(data: dict, profile: dict, doc_type: str, lang: str) -> tuple[BytesIO, str]:
    labels = _labels(lang)
    title = str(data.get("title") or "Mavzu").strip()
    name = (profile or {}).get("name") or ""
    group = (profile or {}).get("group_name") or ""
    university = (profile or {}).get("university") or ""
    teacher = (profile or {}).get("teacher") or ""
    doc_label = DOC_LABELS.get(doc_type, {}).get(lang, doc_type)
    year = datetime.now().year

    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)
    section.different_first_page_header_footer = True
    _add_page_numbers(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)

    # --- Titul varag'i ---
    if university:
        _para(
            doc,
            university.upper(),
            size=14,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            indent=0,
            line=1.0,
        )
        _para(doc, "", indent=0, line=1.0)

    for _ in range(4):
        _para(doc, "", indent=0, line=1.0)

    _para(
        doc,
        doc_label.upper(),
        size=20,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        indent=0,
        line=1.0,
    )

    for _ in range(3):
        _para(doc, "", indent=0, line=1.0)

    _para(
        doc,
        f"{labels['topic']} {title}",
        size=18,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        indent=0,
        line=1.2,
    )

    for _ in range(5):
        _para(doc, "", indent=0, line=1.0)

    if name:
        _para(
            doc,
            f"{labels['prepared']} {name}",
            size=14,
            align=WD_ALIGN_PARAGRAPH.RIGHT,
            indent=0,
            line=1.0,
        )
    if group:
        _para(
            doc,
            f"{labels['group']} {group}",
            size=14,
            align=WD_ALIGN_PARAGRAPH.RIGHT,
            indent=0,
            line=1.0,
        )
    if teacher:
        _para(
            doc,
            f"{labels['supervisor']} {teacher}",
            size=14,
            align=WD_ALIGN_PARAGRAPH.RIGHT,
            indent=0,
            line=1.0,
        )

    for _ in range(6):
        _para(doc, "", indent=0, line=1.0)

    _para(
        doc,
        str(year),
        size=14,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        indent=0,
        line=1.0,
    )

    doc.add_page_break()

    # --- Mundarija ---
    _para(
        doc,
        labels["contents"],
        size=16,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        indent=0,
        after=12,
        line=1.5,
    )
    for section_data in data.get("sections", []):
        heading = section_data.get("heading", "").strip()
        if heading:
            _para(doc, heading, size=14, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0, after=4, line=1.5)

    doc.add_page_break()

    # --- Kirish ---
    intro = data.get("intro") or []
    if intro:
        _para(
            doc,
            labels["intro"],
            size=14,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            indent=0,
            after=8,
            line=1.5,
        )
        for paragraph in intro:
            _para(doc, paragraph, after=6)

    # --- Bo'limlar ---
    for section_data in data.get("sections", []):
        heading = section_data.get("heading", "").strip()
        if heading:
            _heading(doc, heading)
        for paragraph in section_data.get("paragraphs", []):
            _para(doc, paragraph, after=6)
        for bullet in section_data.get("bullets", []):
            p = doc.add_paragraph(style="List Bullet")
            pf = p.paragraph_format
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.space_after = Pt(4)
            pf.line_spacing = 1.5
            run = p.add_run(bullet)
            _set_run_font(run, size=14)

    # --- Xulosa ---
    conclusion = data.get("conclusion") or []
    if conclusion:
        _heading(doc, labels["conclusion"])
        for paragraph in conclusion:
            _para(doc, paragraph, after=6)

    # --- Adabiyotlar ---
    sources = data.get("sources") or []
    if sources:
        _heading(doc, labels["sources"])
        for index, source in enumerate(sources, start=1):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.left_indent = Cm(0.75)
            pf.first_line_indent = Cm(-0.75)
            pf.space_after = Pt(4)
            pf.line_spacing = 1.5
            run = p.add_run(f"{index}. {source}")
            _set_run_font(run, size=14)

    doc.core_properties.title = title
    doc.core_properties.author = name or "TalabaAI"
    doc.core_properties.comments = "TalabaAI tomonidan tayyorlangan qoralama"

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    filename = f"{doc_type}_{slugify(title)}.docx"
    return buffer, filename


# ---------------------------------------------------------------------------
# PPTX — 6 xil dizayn (theme)
# ---------------------------------------------------------------------------

def _rgb(value: str) -> PptxRGB:
    return PptxRGB.from_string(value)


THEMES: dict[str, dict] = {
    "navy": {
        "layout": "bar",
        "title_bg": _rgb("0B1F3A"),
        "title_fg": _rgb("FFFFFF"),
        "subtitle_fg": _rgb("B8C7E0"),
        "content_bg": _rgb("FFFFFF"),
        "heading": _rgb("0B1F3A"),
        "body": _rgb("1E293B"),
        "accent": _rgb("2F80ED"),
        "footer": _rgb("5A6B82"),
        "line": _rgb("D8E2F0"),
        "tint": _rgb("16325C"),
    },
    "light": {
        "layout": "top",
        "title_bg": _rgb("FFFFFF"),
        "title_fg": _rgb("0F172A"),
        "subtitle_fg": _rgb("475569"),
        "content_bg": _rgb("FFFFFF"),
        "heading": _rgb("0F172A"),
        "body": _rgb("334155"),
        "accent": _rgb("2563EB"),
        "footer": _rgb("64748B"),
        "line": _rgb("E2E8F0"),
        "tint": _rgb("E8F0FE"),
    },
    "emerald": {
        "layout": "corner",
        "title_bg": _rgb("06281F"),
        "title_fg": _rgb("FFFFFF"),
        "subtitle_fg": _rgb("A7D8C6"),
        "content_bg": _rgb("FBFDF9"),
        "heading": _rgb("064E3B"),
        "body": _rgb("1F2937"),
        "accent": _rgb("10B981"),
        "footer": _rgb("55746A"),
        "line": _rgb("D1E7DD"),
        "tint": _rgb("0B3B2E"),
    },
    "violet": {
        "layout": "block",
        "title_bg": _rgb("2A1454"),
        "title_fg": _rgb("FFFFFF"),
        "subtitle_fg": _rgb("D6C7F5"),
        "content_bg": _rgb("FFFFFF"),
        "heading": _rgb("3B1D6E"),
        "body": _rgb("2B2440"),
        "accent": _rgb("8B5CF6"),
        "footer": _rgb("6B6382"),
        "line": _rgb("E6DDF7"),
        "tint": _rgb("3B2170"),
    },
    "crimson": {
        "layout": "frame",
        "title_bg": _rgb("3B0A12"),
        "title_fg": _rgb("FFFFFF"),
        "subtitle_fg": _rgb("F3C1C8"),
        "content_bg": _rgb("FFFDFC"),
        "heading": _rgb("7F1D1D"),
        "body": _rgb("2F2325"),
        "accent": _rgb("E11D48"),
        "footer": _rgb("7A5B60"),
        "line": _rgb("F5D5DB"),
        "tint": _rgb("55101C"),
    },
    "graphite": {
        "layout": "minimal",
        "title_bg": _rgb("F5F5F4"),
        "title_fg": _rgb("111111"),
        "subtitle_fg": _rgb("525252"),
        "content_bg": _rgb("FFFFFF"),
        "heading": _rgb("111111"),
        "body": _rgb("262626"),
        "accent": _rgb("DC2626"),
        "footer": _rgb("737373"),
        "line": _rgb("D4D4D4"),
        "tint": _rgb("E5E5E5"),
    },
}

THEME_ORDER = ("navy", "light", "emerald", "violet", "crimson", "graphite")
DEFAULT_THEME = "navy"


def _textbox(slide, left, top, width, height, text, size, bold=False, color=None,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Arial"):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = PptxPt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
    run.font.name = font
    return box


def _rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def _outline(slide, left, top, width, height, color, width_pt=1.5):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.background()
    shape.line.color.rgb = color
    shape.line.width = PptxPt(width_pt)
    shape.shadow.inherit = False
    return shape


def _badge(slide, left, top, size, text, fill, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(size), Inches(size)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = False
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.size = PptxPt(11)
    run.font.bold = True
    run.font.color.rgb = color
    run.font.name = "Arial"


def _background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _title_size(title: str, width: float) -> int:
    if width < 8.5:
        if len(title) <= 45:
            return 36
        if len(title) <= 70:
            return 30
        return 24
    if len(title) <= 65:
        return 40
    if len(title) <= 100:
        return 32
    return 26


def _title_slide(prs, title: str, subtitle: str, theme: dict):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["title_bg"])
    layout = theme["layout"]
    accent = theme["accent"]
    year = str(datetime.now().year)
    label_color = theme["subtitle_fg"]

    if layout == "bar":
        _rect(slide, 0, 0, 0.18, 7.5, accent)
        _textbox(slide, 0.9, 0.7, 6, 0.4, "TalabaAI", 12, True, label_color)
        _textbox(slide, 0.9, 1.95, 11.6, 2.45, title, _title_size(title, 11.6), True,
                 theme["title_fg"], anchor=MSO_ANCHOR.BOTTOM)
        if subtitle:
            _textbox(slide, 0.9, 4.55, 11.6, 0.9, subtitle, 20, False, theme["subtitle_fg"])
        _rect(slide, 0.9, 6.35, 11.55, 0.02, accent)
        _textbox(slide, 10.9, 6.55, 1.55, 0.4, year, 12, False, label_color,
                 align=PP_ALIGN.RIGHT)

    elif layout == "top":
        _rect(slide, 0, 0, 13.333, 0.22, accent)
        _rect(slide, 9.35, 1.0, 3.35, 5.2, theme["tint"])
        _rect(slide, 9.35, 1.0, 0.06, 5.2, accent)
        _textbox(slide, 0.9, 0.8, 6, 0.4, "TalabaAI", 12, True, theme["footer"])
        _textbox(slide, 0.9, 2.0, 8.1, 2.45, title, _title_size(title, 8.1), True,
                 theme["title_fg"], anchor=MSO_ANCHOR.BOTTOM)
        if subtitle:
            _textbox(slide, 0.9, 4.6, 8.1, 0.9, subtitle, 20, False, theme["subtitle_fg"])
        _rect(slide, 0.9, 6.35, 8.1, 0.02, theme["line"])
        _textbox(slide, 10.9, 6.55, 1.55, 0.4, year, 12, False, theme["footer"],
                 align=PP_ALIGN.RIGHT)

    elif layout == "corner":
        _rect(slide, 0, 0, 0.18, 7.5, accent)
        _rect(slide, 10.2, 5.35, 3.13, 2.15, theme["tint"])
        _rect(slide, 10.2, 5.35, 3.13, 0.07, accent)
        _textbox(slide, 0.9, 0.7, 6, 0.4, "TalabaAI", 12, True, label_color)
        _textbox(slide, 0.9, 1.95, 8.9, 2.45, title, _title_size(title, 8.9), True,
                 theme["title_fg"], anchor=MSO_ANCHOR.BOTTOM)
        if subtitle:
            _textbox(slide, 0.9, 4.55, 8.9, 0.9, subtitle, 20, False, theme["subtitle_fg"])
        _rect(slide, 0.9, 6.35, 8.8, 0.02, accent)
        _textbox(slide, 10.9, 6.55, 1.55, 0.4, year, 12, False, theme["subtitle_fg"],
                 align=PP_ALIGN.RIGHT)

    elif layout == "block":
        _rect(slide, 9.15, 0, 4.183, 7.5, accent)
        _rect(slide, 9.15, 0, 0.08, 7.5, theme["tint"])
        _textbox(slide, 0.9, 0.7, 6, 0.4, "TalabaAI", 12, True, label_color)
        _textbox(slide, 0.9, 1.95, 7.6, 2.45, title, _title_size(title, 7.6), True,
                 theme["title_fg"], anchor=MSO_ANCHOR.BOTTOM)
        if subtitle:
            _textbox(slide, 0.9, 4.55, 7.6, 0.9, subtitle, 20, False, theme["subtitle_fg"])
        _rect(slide, 0.9, 6.35, 7.5, 0.02, theme["subtitle_fg"])
        _textbox(slide, 10.1, 6.55, 2.5, 0.4, year, 12, False, theme["title_fg"],
                 align=PP_ALIGN.RIGHT)

    elif layout == "frame":
        _outline(slide, 0.45, 0.4, 12.43, 6.7, accent, 1.5)
        _rect(slide, 0.45, 0.4, 0.6, 0.08, accent)
        _textbox(slide, 0.9, 0.8, 6, 0.4, "TalabaAI", 12, True, label_color)
        _textbox(slide, 0.9, 2.0, 11.4, 2.45, title, _title_size(title, 11.4), True,
                 theme["title_fg"], anchor=MSO_ANCHOR.BOTTOM)
        if subtitle:
            _textbox(slide, 0.9, 4.6, 11.4, 0.9, subtitle, 20, False, theme["subtitle_fg"])
        _textbox(slide, 10.9, 6.55, 1.55, 0.4, year, 12, False, theme["subtitle_fg"],
                 align=PP_ALIGN.RIGHT)

    else:  # minimal
        _rect(slide, 0.9, 1.2, 0.9, 0.08, accent)
        _textbox(slide, 0.9, 0.8, 6, 0.4, "TalabaAI", 12, True, theme["footer"])
        _textbox(slide, 0.9, 2.0, 11.4, 2.45, title, _title_size(title, 11.4), True,
                 theme["title_fg"], anchor=MSO_ANCHOR.BOTTOM)
        if subtitle:
            _textbox(slide, 0.9, 4.6, 11.4, 0.9, subtitle, 20, False, theme["subtitle_fg"])
        _rect(slide, 0.9, 6.35, 11.55, 0.015, theme["line"])
        _textbox(slide, 10.9, 6.55, 1.55, 0.4, year, 12, False, theme["footer"],
                 align=PP_ALIGN.RIGHT)

    return slide


def _content_slide(prs, heading: str, bullets: list[str], index: int, notes: str, theme: dict):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["content_bg"])
    layout = theme["layout"]
    accent = theme["accent"]

    if layout == "bar":
        _rect(slide, 0, 0, 0.18, 7.5, accent)
        left, top, width = 0.75, 0.55, 11.6
        _rect(slide, 0.75, 1.55, 11.6, 0.02, theme["line"])
    elif layout == "top":
        _rect(slide, 0, 0, 13.333, 0.16, accent)
        left, top, width = 0.75, 0.6, 11.6
        _rect(slide, 0.75, 1.6, 11.6, 0.02, theme["line"])
    elif layout == "corner":
        _rect(slide, 0, 0, 0.18, 7.5, accent)
        left, top, width = 0.75, 0.55, 11.6
        _rect(slide, 0.75, 1.52, 1.6, 0.08, accent)
    elif layout == "block":
        _rect(slide, 0, 0, 0.32, 7.5, accent)
        left, top, width = 0.9, 0.55, 11.2
        _rect(slide, 0.9, 1.55, 11.2, 0.02, theme["line"])
    elif layout == "frame":
        _rect(slide, 0.45, 0.4, 12.43, 0.02, accent)
        _rect(slide, 0.45, 7.08, 12.43, 0.02, accent)
        left, top, width = 0.85, 0.65, 11.2
    else:  # minimal
        left, top, width = 0.85, 0.6, 11.2
        _rect(slide, 0.85, 1.6, 11.2, 0.015, theme["line"])
        _rect(slide, 0.85, 1.47, 0.12, 0.12, accent)

    heading_size = 30 if len(heading) <= 55 else 24
    _textbox(slide, left, top, width, 1.0, heading, heading_size, True, theme["heading"],
             anchor=MSO_ANCHOR.MIDDLE)

    total_chars = sum(len(b) for b in bullets)
    if len(bullets) >= 7 or total_chars > 700:
        size = 16
    elif total_chars > 450:
        size = 18
    else:
        size = 20

    box = slide.shapes.add_textbox(Inches(0.8), Inches(1.9), Inches(11.6), Inches(4.8))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0

    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = PptxPt(12)
        p.line_spacing = 1.15
        dot = p.add_run()
        dot.text = "•  "
        dot.font.size = PptxPt(size)
        dot.font.bold = True
        dot.font.color.rgb = accent
        dot.font.name = "Arial"
        run = p.add_run()
        run.text = bullet
        run.font.size = PptxPt(size)
        run.font.color.rgb = theme["body"]
        run.font.name = "Arial"

    _textbox(slide, left, 6.95, 4, 0.3, "TalabaAI", 10, False, theme["footer"])
    if layout == "block":
        _badge(slide, 12.0, 6.72, 0.5, f"{index:02d}", accent, theme["title_fg"])
    else:
        _textbox(slide, 11.85, 6.95, 0.7, 0.3, f"{index:02d}", 10, False, theme["footer"],
                 align=PP_ALIGN.RIGHT)

    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def build_pptx(data: dict, lang: str, topic: str, theme: str = DEFAULT_THEME) -> tuple[BytesIO, str]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    theme_cfg = THEMES.get(theme, THEMES[DEFAULT_THEME])
    title = str(data.get("title") or topic).strip()
    subtitle = str(data.get("subtitle") or "").strip()
    _title_slide(prs, title, subtitle, theme_cfg)

    for i, slide_data in enumerate(data.get("slides", []), start=1):
        heading = str(slide_data.get("title") or "").strip()
        if not heading:
            continue
        bullets = [str(b) for b in slide_data.get("bullets") or [] if str(b).strip()]
        notes = str(slide_data.get("notes") or "").strip()
        _content_slide(prs, heading, bullets, i, notes, theme_cfg)

    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    filename = f"presentation_{slugify(title)}.pptx"
    return buffer, filename
