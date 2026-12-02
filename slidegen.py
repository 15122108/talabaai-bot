"""PPTX shablon dvigateli: Gamma/Canva uslubidagi avtomatik slayd joylashuvi."""
from datetime import datetime
from io import BytesIO

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Shablonlar (theme)
# ---------------------------------------------------------------------------

THEMES: dict[str, dict] = {
    "navy": {
        "layout": "bar",
        "title_bg": RGBColor.from_string("0B1F3A"),
        "title_fg": RGBColor.from_string("FFFFFF"),
        "subtitle_fg": RGBColor.from_string("B8C7E0"),
        "content_bg": RGBColor.from_string("FFFFFF"),
        "heading": RGBColor.from_string("0B1F3A"),
        "body": RGBColor.from_string("1E293B"),
        "accent": RGBColor.from_string("2F80ED"),
        "footer": RGBColor.from_string("5A6B82"),
        "line": RGBColor.from_string("D8E2F0"),
        "tint": RGBColor.from_string("16325C"),
        "card": RGBColor.from_string("F1F5FB"),
        "card_alt": RGBColor.from_string("E3EBF7"),
        "accent_soft": RGBColor.from_string("DBEAFE"),
    },
    "light": {
        "layout": "top",
        "title_bg": RGBColor.from_string("FFFFFF"),
        "title_fg": RGBColor.from_string("0F172A"),
        "subtitle_fg": RGBColor.from_string("475569"),
        "content_bg": RGBColor.from_string("FFFFFF"),
        "heading": RGBColor.from_string("0F172A"),
        "body": RGBColor.from_string("334155"),
        "accent": RGBColor.from_string("2563EB"),
        "footer": RGBColor.from_string("64748B"),
        "line": RGBColor.from_string("E2E8F0"),
        "tint": RGBColor.from_string("E8F0FE"),
        "card": RGBColor.from_string("F1F5F9"),
        "card_alt": RGBColor.from_string("E2E8F0"),
        "accent_soft": RGBColor.from_string("DBEAFE"),
    },
    "emerald": {
        "layout": "corner",
        "title_bg": RGBColor.from_string("06281F"),
        "title_fg": RGBColor.from_string("FFFFFF"),
        "subtitle_fg": RGBColor.from_string("A7D8C6"),
        "content_bg": RGBColor.from_string("FBFDF9"),
        "heading": RGBColor.from_string("064E3B"),
        "body": RGBColor.from_string("1F2937"),
        "accent": RGBColor.from_string("10B981"),
        "footer": RGBColor.from_string("55746A"),
        "line": RGBColor.from_string("D1E7DD"),
        "tint": RGBColor.from_string("0B3B2E"),
        "card": RGBColor.from_string("ECFDF5"),
        "card_alt": RGBColor.from_string("D1FAE5"),
        "accent_soft": RGBColor.from_string("A7F3D0"),
    },
    "violet": {
        "layout": "block",
        "title_bg": RGBColor.from_string("2A1454"),
        "title_fg": RGBColor.from_string("FFFFFF"),
        "subtitle_fg": RGBColor.from_string("D6C7F5"),
        "content_bg": RGBColor.from_string("FFFFFF"),
        "heading": RGBColor.from_string("3B1D6E"),
        "body": RGBColor.from_string("2B2440"),
        "accent": RGBColor.from_string("8B5CF6"),
        "footer": RGBColor.from_string("6B6382"),
        "line": RGBColor.from_string("E6DDF7"),
        "tint": RGBColor.from_string("3B2170"),
        "card": RGBColor.from_string("F5F3FF"),
        "card_alt": RGBColor.from_string("EDE9FE"),
        "accent_soft": RGBColor.from_string("DDD6FE"),
    },
    "crimson": {
        "layout": "frame",
        "title_bg": RGBColor.from_string("3B0A12"),
        "title_fg": RGBColor.from_string("FFFFFF"),
        "subtitle_fg": RGBColor.from_string("F3C1C8"),
        "content_bg": RGBColor.from_string("FFFDFC"),
        "heading": RGBColor.from_string("7F1D1D"),
        "body": RGBColor.from_string("2F2325"),
        "accent": RGBColor.from_string("E11D48"),
        "footer": RGBColor.from_string("7A5B60"),
        "line": RGBColor.from_string("F5D5DB"),
        "tint": RGBColor.from_string("55101C"),
        "card": RGBColor.from_string("FFF1F2"),
        "card_alt": RGBColor.from_string("FFE4E6"),
        "accent_soft": RGBColor.from_string("FECDD3"),
    },
    "graphite": {
        "layout": "minimal",
        "title_bg": RGBColor.from_string("F5F5F4"),
        "title_fg": RGBColor.from_string("111111"),
        "subtitle_fg": RGBColor.from_string("525252"),
        "content_bg": RGBColor.from_string("FFFFFF"),
        "heading": RGBColor.from_string("111111"),
        "body": RGBColor.from_string("262626"),
        "accent": RGBColor.from_string("DC2626"),
        "footer": RGBColor.from_string("737373"),
        "line": RGBColor.from_string("D4D4D4"),
        "tint": RGBColor.from_string("E5E5E5"),
        "card": RGBColor.from_string("F5F5F4"),
        "card_alt": RGBColor.from_string("E7E5E4"),
        "accent_soft": RGBColor.from_string("FEE2E2"),
    },
}

THEME_ORDER = ("navy", "light", "emerald", "violet", "crimson", "graphite")
DEFAULT_THEME = "navy"

SLIDE_LABELS = {
    "uz": {
        "agenda": "Reja",
        "conclusion": "Xulosa",
        "thankyou": "Rahmat!",
        "questions": "Savollaringiz bormi?",
        "quote": "Fikr",
        "section": "Bo'lim",
    },
    "ru": {
        "agenda": "План",
        "conclusion": "Заключение",
        "thankyou": "Спасибо!",
        "questions": "Есть вопросы?",
        "quote": "Цитата",
        "section": "Раздел",
    },
    "en": {
        "agenda": "Agenda",
        "conclusion": "Conclusion",
        "thankyou": "Thank you!",
        "questions": "Any questions?",
        "quote": "Quote",
        "section": "Section",
    },
}

VALID_LAYOUTS = {
    "agenda",
    "bullets",
    "two_column",
    "stats",
    "timeline",
    "quote",
    "section",
    "conclusion",
    "thankyou",
}

# ---------------------------------------------------------------------------
# Pastki yordamchilar
# ---------------------------------------------------------------------------


def _textbox(slide, left, top, width, height, text, size, bold=False, color=None,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Arial",
             italic=False, line_spacing=None):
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
    if line_spacing:
        p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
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


def _outline(slide, left, top, width, height, color, width_pt=1.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.background()
    shape.line.color.rgb = color
    shape.line.width = Pt(width_pt)
    shape.shadow.inherit = False
    return shape


def _rounded(slide, left, top, width, height, fill, radius=0.12, line=None,
             line_width=1.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    shape.shadow.inherit = False
    try:
        shape.adjustments[0] = radius
    except Exception:
        pass
    return shape


def _circle(slide, left, top, size, fill, text=None, color=None, font_size=11,
            bold=True):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(size), Inches(size)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    if text is not None:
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
        run.font.size = Pt(font_size)
        run.font.bold = bold
        if color is not None:
            run.font.color.rgb = color
        run.font.name = "Arial"
    return shape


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


def _body_size(text: str, large: int = 19, mid: int = 17, small: int = 15) -> int:
    length = len(text)
    if length <= 60:
        return large
    if length <= 100:
        return mid
    return small


def _set_notes(slide, data: dict) -> None:
    notes = str(data.get("notes") or "").strip()
    if notes:
        slide.notes_slide.notes_text_frame.text = notes


def _new_slide(prs, theme: dict):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["content_bg"])
    layout = theme["layout"]
    if layout == "bar":
        _rect(slide, 0, 0, 0.16, 7.5, theme["accent"])
        _circle(slide, 11.4, -1.5, 3.8, theme["card"])
    elif layout == "top":
        _rect(slide, 0, 0, 13.333, 0.16, theme["accent"])
        _rounded(slide, 10.9, 5.9, 3.2, 2.3, theme["card"], radius=0.25)
    elif layout == "corner":
        _rect(slide, 0, 0, 0.16, 7.5, theme["accent"])
        _rounded(slide, 10.9, -0.9, 3.4, 2.1, theme["card"], radius=0.25)
    elif layout == "block":
        _rect(slide, 13.05, 0, 0.28, 7.5, theme["accent"])
        _rect(slide, 0, 0, 0.07, 7.5, theme["card_alt"])
    elif layout == "frame":
        _outline(slide, 0.28, 0.28, 12.77, 6.94, theme["line"], 1.0)
        _rect(slide, 0.28, 0.28, 1.0, 0.06, theme["accent"])
    else:
        _rect(slide, 12.35, 0.45, 0.12, 0.12, theme["accent"])
    return slide


def _header(slide, heading: str, theme: dict) -> None:
    _rect(slide, 0.75, 0.52, 0.55, 0.07, theme["accent"])
    size = 30 if len(heading) <= 55 else 25
    _textbox(slide, 0.75, 0.72, 11.8, 0.9, heading, size, True, theme["heading"],
             anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0.75, 1.78, 11.83, 0.015, theme["line"])


def _footer(slide, theme: dict, index: int) -> None:
    _textbox(slide, 0.75, 7.0, 4, 0.28, "TalabaAI", 9, False, theme["footer"])
    _textbox(slide, 11.85, 7.0, 0.75, 0.28, f"{index:02d}", 9, False,
             theme["footer"], align=PP_ALIGN.RIGHT)


def _bullet_paragraphs(slide, left, top, width, height, bullets, size, theme,
                       space_after=9):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.1
        dot = p.add_run()
        dot.text = "•  "
        dot.font.size = Pt(size)
        dot.font.bold = True
        dot.font.color.rgb = theme["accent"]
        dot.font.name = "Arial"
        run = p.add_run()
        run.text = str(bullet)
        run.font.size = Pt(size)
        run.font.color.rgb = theme["body"]
        run.font.name = "Arial"
    return box


# ---------------------------------------------------------------------------
# Titul slaydi
# ---------------------------------------------------------------------------


def _title_slide(prs, title: str, subtitle: str, theme: dict):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["title_bg"])
    layout = theme["layout"]
    accent = theme["accent"]
    year = str(datetime.now().year)
    label_color = theme["subtitle_fg"]

    if layout == "bar":
        _circle(slide, 10.4, -1.5, 4.4, theme["tint"])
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


# ---------------------------------------------------------------------------
# Kontent slaydlari
# ---------------------------------------------------------------------------


def _layout_bullets(prs, data, index, theme, lang):
    slide = _new_slide(prs, theme)
    bullets = [str(b) for b in data.get("bullets") or [] if str(b).strip()][:6]
    _header(slide, data.get("title") or SLIDE_LABELS[lang]["agenda"], theme)

    n = len(bullets) or 1
    if n <= 3:
        cols, rows = 1, n
    elif n == 4:
        cols, rows = 2, 2
    else:
        cols, rows = 2, 3

    gap = 0.22
    total_w = 11.83
    card_w = total_w if cols == 1 else (total_w - 0.25) / 2
    card_h = min((4.75 - gap * (rows - 1)) / rows, 2.1)

    for i, bullet in enumerate(bullets or ["…"]):
        row, col = divmod(i, cols)
        full = cols == 2 and n % 2 == 1 and i == n - 1
        x = 0.75 if full else 0.75 + col * (card_w + 0.25)
        width = total_w if full else card_w
        y = 2.0 + row * (card_h + gap)

        _rounded(slide, x, y, width, card_h, theme["card"] if i % 2 == 0 else theme["card_alt"])
        _rounded(slide, x + 0.02, y + card_h * 0.18, 0.06, card_h * 0.64, theme["accent"],
                 radius=0.5)
        _circle(slide, x + 0.28, y + card_h / 2 - 0.26, 0.52, theme["accent"],
                str(i + 1), theme["title_fg"], 12)
        _textbox(slide, x + 0.98, y + 0.14, width - 1.22, card_h - 0.28, bullet,
                 _body_size(bullet, 19, 17, 15), False, theme["body"],
                 anchor=MSO_ANCHOR.MIDDLE)

    _footer(slide, theme, index)
    _set_notes(slide, data)
    return slide


def _layout_agenda(prs, data, index, theme, lang):
    slide = _new_slide(prs, theme)
    bullets = [str(b) for b in data.get("bullets") or [] if str(b).strip()][:6]
    _header(slide, data.get("title") or SLIDE_LABELS[lang]["agenda"], theme)

    n = len(bullets) or 1
    cols = 2 if n > 3 else 1
    rows = (n + cols - 1) // cols
    gap = 0.2
    total_w = 11.83
    card_w = total_w if cols == 1 else (total_w - 0.25) / 2
    card_h = min((4.75 - gap * (rows - 1)) / rows, 1.55)

    for i, bullet in enumerate(bullets or ["…"]):
        row, col = divmod(i, cols)
        full = cols == 2 and n % 2 == 1 and i == n - 1
        x = 0.75 if full else 0.75 + col * (card_w + 0.25)
        width = total_w if full else card_w
        y = 2.0 + row * (card_h + gap)

        _rounded(slide, x, y, width, card_h, theme["card"] if i % 2 == 0 else theme["card_alt"])
        _circle(slide, x + 0.3, y + card_h / 2 - 0.31, 0.62, theme["accent"],
                f"{i + 1:02d}", theme["title_fg"], 13)
        _textbox(slide, x + 1.12, y + 0.14, width - 1.35, card_h - 0.28, bullet,
                 _body_size(bullet, 20, 18, 16), True, theme["heading"],
                 anchor=MSO_ANCHOR.MIDDLE)

    _footer(slide, theme, index)
    _set_notes(slide, data)
    return slide


def _layout_two_column(prs, data, index, theme, lang):
    slide = _new_slide(prs, theme)
    _header(slide, data.get("title") or SLIDE_LABELS[lang]["agenda"], theme)

    columns = data.get("columns") or []
    columns = columns[:2]
    while len(columns) < 2:
        columns.append({"heading": "", "bullets": []})

    for i, column in enumerate(columns):
        x = 0.75 if i == 0 else 6.8
        width = 5.78
        y, height = 2.0, 4.75
        _rounded(slide, x, y, width, height, theme["card"] if i == 0 else theme["card_alt"])
        _rect(slide, x, y, width, 0.08, theme["accent"])
        heading = str(column.get("heading") or "").strip()
        if heading:
            _textbox(slide, x + 0.35, y + 0.3, width - 0.7, 0.55, heading, 21, True,
                     theme["heading"], anchor=MSO_ANCHOR.MIDDLE)
        _rect(slide, x + 0.35, y + 0.98, width - 0.7, 0.015, theme["line"])
        bullets = [str(b) for b in column.get("bullets") or [] if str(b).strip()][:6]
        _bullet_paragraphs(slide, x + 0.35, y + 1.15, width - 0.7, height - 1.4,
                           bullets, 16, theme, 8)

    _footer(slide, theme, index)
    _set_notes(slide, data)
    return slide


def _layout_stats(prs, data, index, theme, lang):
    slide = _new_slide(prs, theme)
    _header(slide, data.get("title") or SLIDE_LABELS[lang]["agenda"], theme)

    stats = data.get("stats") or []
    stats = stats[:4]
    n = len(stats)
    gap = 0.25
    total_w = 11.83
    card_w = (total_w - gap * (n - 1)) / n
    y, height = 2.15, 3.55

    for i, stat in enumerate(stats):
        x = 0.75 + i * (card_w + gap)
        _rounded(slide, x, y, card_w, height, theme["card"] if i % 2 == 0 else theme["card_alt"])
        _rect(slide, x, y, card_w, 0.08, theme["accent"])
        value = str(stat.get("value") or "").strip()
        label = str(stat.get("label") or "").strip()
        _textbox(slide, x + 0.2, y + 0.55, card_w - 0.4, 1.1, value,
                 40 if n == 4 else 48, True, theme["accent"],
                 anchor=MSO_ANCHOR.MIDDLE)
        _rect(slide, x + 0.2, y + 1.75, card_w - 0.4, 0.02, theme["line"])
        _textbox(slide, x + 0.2, y + 1.95, card_w - 0.4, height - 2.15, label,
                 15, False, theme["body"])

    _footer(slide, theme, index)
    _set_notes(slide, data)
    return slide


def _layout_timeline(prs, data, index, theme, lang):
    slide = _new_slide(prs, theme)
    _header(slide, data.get("title") or SLIDE_LABELS[lang]["agenda"], theme)

    steps = data.get("steps") or []
    steps = steps[:5]
    n = len(steps)
    step_w = 11.83 / n
    line_y = 3.55

    _rect(slide, 0.75 + step_w * 0.25, line_y, 11.83 - step_w * 0.5, 0.02, theme["line"])

    for i, step in enumerate(steps):
        center = 0.75 + step_w * (i + 0.5)
        _circle(slide, center - 0.29, line_y - 0.29, 0.58, theme["accent"],
                f"{i + 1}", theme["title_fg"], 13)
        card_w = step_w - 0.22
        card_x = center - card_w / 2
        if i % 2 == 0:
            card_y, card_h = 1.95, 1.2
        else:
            card_y, card_h = 4.18, 1.45
        _rounded(slide, card_x, card_y, card_w, card_h, theme["card"] if i % 2 == 0 else theme["card_alt"])
        label = str(step.get("label") or "").strip()
        text = str(step.get("text") or "").strip()
        _textbox(slide, card_x + 0.14, card_y + 0.12, card_w - 0.28, 0.34,
                 label, 14, True, theme["heading"])
        _textbox(slide, card_x + 0.14, card_y + 0.46, card_w - 0.28, card_h - 0.56,
                 text, 12, False, theme["body"])

    _footer(slide, theme, index)
    _set_notes(slide, data)
    return slide


def _layout_quote(prs, data, index, theme, lang):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["title_bg"])
    _circle(slide, 10.6, -1.3, 4.2, theme["tint"])
    _circle(slide, -1.4, 5.7, 3.0, theme["tint"])

    quote = str(data.get("quote") or "").strip()
    author = str(data.get("author") or "").strip()
    _textbox(slide, 0.8, 0.35, 2.0, 1.8, "“", 120, True, theme["accent"])
    size = 30 if len(quote) <= 160 else 26 if len(quote) <= 260 else 22
    _textbox(slide, 1.55, 1.55, 10.35, 3.8, quote, size, False, theme["title_fg"],
             italic=True, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
    _rect(slide, 1.55, 5.55, 1.2, 0.04, theme["accent"])
    if author:
        _textbox(slide, 1.55, 5.75, 8.0, 0.45, author, 16, True, theme["subtitle_fg"])
    _textbox(slide, 1.55, 6.95, 4, 0.28, "TalabaAI", 9, False, theme["subtitle_fg"])
    _textbox(slide, 11.85, 6.95, 0.75, 0.28, f"{index:02d}", 9, False,
             theme["subtitle_fg"], align=PP_ALIGN.RIGHT)
    _set_notes(slide, data)
    return slide


def _layout_section(prs, data, index, theme, lang):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["title_bg"])
    _circle(slide, 10.5, -1.4, 4.4, theme["tint"])
    _rect(slide, 0, 0, 0.18, 7.5, theme["accent"])

    number = str(data.get("number") or f"{index:02d}")
    _textbox(slide, 0.85, 1.35, 2.3, 1.7, number, 90, True, theme["accent"])
    _textbox(slide, 3.3, 2.15, 9.2, 1.7, data.get("title") or SLIDE_LABELS[lang]["section"],
             40, True, theme["title_fg"], anchor=MSO_ANCHOR.MIDDLE)
    subtitle = str(data.get("subtitle") or "").strip()
    if subtitle:
        _textbox(slide, 3.3, 3.95, 8.6, 1.0, subtitle, 18, False, theme["subtitle_fg"])
    _rect(slide, 3.3, 5.35, 2.0, 0.04, theme["accent"])
    _textbox(slide, 3.3, 6.95, 4, 0.28, "TalabaAI", 9, False, theme["subtitle_fg"])
    _textbox(slide, 11.85, 6.95, 0.75, 0.28, f"{index:02d}", 9, False,
             theme["subtitle_fg"], align=PP_ALIGN.RIGHT)
    _set_notes(slide, data)
    return slide


def _layout_conclusion(prs, data, index, theme, lang):
    slide = _new_slide(prs, theme)
    bullets = [str(b) for b in data.get("bullets") or [] if str(b).strip()][:5]
    _header(slide, data.get("title") or SLIDE_LABELS[lang]["conclusion"], theme)

    n = len(bullets) or 1
    gap = 0.16
    height = (4.75 - gap * (n - 1)) / n
    for i, bullet in enumerate(bullets or ["…"]):
        y = 2.0 + i * (height + gap)
        _rounded(slide, 0.75, y, 11.83, height, theme["card"] if i % 2 == 0 else theme["card_alt"])
        _circle(slide, 1.0, y + height / 2 - 0.24, 0.48, theme["accent"],
                "✓", theme["title_fg"], 15)
        _textbox(slide, 1.65, y + 0.06, 10.7, height - 0.12, bullet,
                 18 if height >= 0.95 else 16, False, theme["body"],
                 anchor=MSO_ANCHOR.MIDDLE)

    _footer(slide, theme, index)
    _set_notes(slide, data)
    return slide


def _layout_thankyou(prs, data, index, theme, lang):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _background(slide, theme["title_bg"])
    _circle(slide, 10.2, -1.6, 4.8, theme["tint"])
    _circle(slide, -1.5, 5.5, 3.4, theme["tint"])
    _rect(slide, 0, 0, 0.18, 7.5, theme["accent"])

    title = str(data.get("title") or SLIDE_LABELS[lang]["thankyou"]).strip()
    subtitle = str(data.get("subtitle") or SLIDE_LABELS[lang]["questions"]).strip()
    _textbox(slide, 0.9, 2.0, 11.5, 1.7, title, 56, True, theme["title_fg"],
             anchor=MSO_ANCHOR.MIDDLE)
    _rect(slide, 0.9, 3.95, 2.2, 0.05, theme["accent"])
    _textbox(slide, 0.9, 4.25, 10.5, 0.8, subtitle, 22, False, theme["subtitle_fg"])
    _textbox(slide, 0.9, 6.95, 4, 0.28, "TalabaAI", 9, False, theme["subtitle_fg"])
    _textbox(slide, 11.85, 6.95, 0.75, 0.28, f"{index:02d}", 9, False,
             theme["subtitle_fg"], align=PP_ALIGN.RIGHT)
    _set_notes(slide, data)
    return slide


def _render_content(prs, data: dict, index: int, theme: dict, lang: str):
    layout = str(data.get("layout") or "bullets").strip().lower()
    if layout not in VALID_LAYOUTS:
        layout = "bullets"
    if layout == "stats" and not data.get("stats"):
        layout = "bullets"
    if layout == "timeline" and not data.get("steps"):
        layout = "bullets"
    if layout == "two_column" and not data.get("columns"):
        layout = "bullets"
    if layout == "quote" and not str(data.get("quote") or "").strip():
        layout = "bullets"
    renderers = {
        "agenda": _layout_agenda,
        "bullets": _layout_bullets,
        "two_column": _layout_two_column,
        "stats": _layout_stats,
        "timeline": _layout_timeline,
        "quote": _layout_quote,
        "section": _layout_section,
        "conclusion": _layout_conclusion,
        "thankyou": _layout_thankyou,
    }
    return renderers[layout](prs, data, index, theme, lang)


def build_pptx(data: dict, lang: str, topic: str, theme: str = DEFAULT_THEME) -> tuple[BytesIO, str]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    theme_cfg = THEMES.get(theme, THEMES[DEFAULT_THEME])
    title = str(data.get("title") or topic).strip()
    subtitle = str(data.get("subtitle") or "").strip()
    _title_slide(prs, title, subtitle, theme_cfg)

    for i, slide_data in enumerate(data.get("slides") or [], start=1):
        if not isinstance(slide_data, dict):
            continue
        heading = str(slide_data.get("title") or "").strip()
        layout = str(slide_data.get("layout") or "").strip().lower()
        if not heading and layout not in ("thankyou", "section"):
            continue
        _render_content(prs, slide_data, i, theme_cfg, lang)

    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    filename = f"presentation_{slugify(title)}.pptx"
    return buffer, filename


def slugify(text: str) -> str:
    text = str(text or "").strip().lower()
    table = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo",
        "ж": "j", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh",
        "ъ": "", "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya",
        "ў": "o", "қ": "q", "ғ": "g", "ҳ": "h", "ʼ": "", "’": "", "'": "",
    }
    result = "".join(table.get(ch, ch) for ch in text)
    result = "".join(ch if ch.isalnum() else "_" for ch in result)
    result = "_".join(part for part in result.split("_") if part)
    return (result[:60] or "presentation")
