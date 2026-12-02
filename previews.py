"""Taqdimot shablonlarini ko'rsatuvchi vizual rasm (Pillow)."""
import os
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from slidegen import THEMES, THEME_ORDER

CANVAS_W, CANVAS_H = 1680, 1075
MARGIN_X = 60
START_Y = 162
GAP_X, GAP_Y = 30, 26
CELL_W, CELL_H = 500, 420
MINI_W, MINI_H = 240, 168
MINI_GAP = 20

BG = "#0B1220"
TITLE_COLOR = "#F8FAFC"
SUBTITLE_COLOR = "#94A3B8"
MUTED_COLOR = "#64748B"
DIVIDER = "#1E293B"

HEADER = {
    "uz": (
        "Taqdimot shablonlari",
        "6 ta professional shablon — AI har bir slayd tartibini o'zi tanlaydi",
    ),
    "ru": (
        "Шаблоны презентаций",
        "6 профессиональных шаблонов — AI сам выбирает макет каждого слайда",
    ),
    "en": (
        "Presentation templates",
        "6 professional templates — AI picks each slide layout automatically",
    ),
}

THEME_NAMES = {
    "uz": {
        "navy": "Akademik",
        "light": "Minimal",
        "emerald": "Tabiat",
        "violet": "Ijodiy",
        "crimson": "Kuchli",
        "graphite": "Grafit",
    },
    "ru": {
        "navy": "Академический",
        "light": "Минимал",
        "emerald": "Природа",
        "violet": "Творческий",
        "crimson": "Сильный",
        "graphite": "Графит",
    },
    "en": {
        "navy": "Academic",
        "light": "Minimal",
        "emerald": "Nature",
        "violet": "Creative",
        "crimson": "Bold",
        "graphite": "Graphite",
    },
}

THEME_DESCRIPTIONS = {
    "uz": {
        "navy": "Rasmiy himoya va ilmiy ishlar",
        "light": "Toza, yorqin va zamonaviy",
        "emerald": "Tabiat, tibbiyot va biznes",
        "violet": "Dizayn, san'at va marketing",
        "crimson": "Kuchli urg'u va muhim fikrlar",
        "graphite": "Monoxrom va jiddiy",
    },
    "ru": {
        "navy": "Официальная защита и наука",
        "light": "Чисто, ярко и современно",
        "emerald": "Природа, медицина и бизнес",
        "violet": "Дизайн, искусство и маркетинг",
        "crimson": "Сильный акцент на главном",
        "graphite": "Монохром и строгость",
    },
    "en": {
        "navy": "Formal defence and research",
        "light": "Clean, bright and modern",
        "emerald": "Nature, medicine and business",
        "violet": "Design, art and marketing",
        "crimson": "Strong emphasis, bold ideas",
        "graphite": "Monochrome and serious",
    },
}

LAYOUT_CHIPS = {
    "uz": "Titul · Reja · 2 ustun · Raqamlar · Jarayon · Xulosa",
    "ru": "Титул · План · 2 колонки · Цифры · Процесс · Вывод",
    "en": "Title · Agenda · Two columns · Stats · Timeline · Conclusion",
}

CONTENT_HEADING = {
    "uz": "Reja",
    "ru": "План",
    "en": "Agenda",
}

AI_BADGE = {
    "uz": "AI tartib",
    "ru": "AI макет",
    "en": "AI layout",
}

LIGHT_BACKGROUNDS = {
    "#ffffff",
    "#f5f5f4",
    "#fbfdf9",
    "#fffdfc",
}

_cache: dict[str, bytes] = {}


def _font(size: int, bold: bool = False):
    fonts_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    names = ["arialbd.ttf", "segoeuib.ttf", "tahomabd.ttf"] if bold else [
        "arial.ttf",
        "segoeui.ttf",
        "tahoma.ttf",
    ]
    for name in names:
        path = fonts_dir / name
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


def _hex(color) -> str:
    return f"#{str(color)}"


def _is_light(color: str) -> bool:
    return color.lower() in LIGHT_BACKGROUNDS


def _mini_title_slide(draw: ImageDraw.ImageDraw, x: int, y: int, theme: dict, name: str):
    w, h = MINI_W, MINI_H
    accent = _hex(theme["accent"])
    bg = _hex(theme["title_bg"])
    fg = _hex(theme["title_fg"])
    sub = _hex(theme["subtitle_fg"])
    tint = _hex(theme["tint"])
    layout = theme["layout"]

    draw.rectangle([x, y, x + w, y + h], fill=bg)

    if layout == "bar":
        draw.rectangle([x, y, x + 5, y + h], fill=accent)
        draw.ellipse([x + w - 62, y - 34, x + w + 34, y + 62], fill=tint)
    elif layout == "top":
        draw.rectangle([x, y, x + w, y + 5], fill=accent)
        draw.rectangle([x + w - 58, y + 16, x + w - 12, y + h - 16], fill=tint)
        draw.rectangle([x + w - 58, y + 16, x + w - 55, y + h - 16], fill=accent)
    elif layout == "corner":
        draw.rectangle([x, y, x + 5, y + h], fill=accent)
        draw.rectangle([x + w - 60, y + h - 48, x + w - 12, y + h - 12], fill=tint)
        draw.rectangle([x + w - 60, y + h - 48, x + w - 12, y + h - 45], fill=accent)
    elif layout == "block":
        draw.rectangle([x + w - 56, y, x + w, y + h], fill=accent)
        draw.rectangle([x + w - 56, y, x + w - 53, y + h], fill=tint)
    elif layout == "frame":
        draw.rectangle([x + 7, y + 6, x + w - 7, y + h - 6], outline=accent, width=1)
        draw.rectangle([x + 7, y + 6, x + 31, y + 9], fill=accent)
    else:  # minimal
        draw.rectangle([x + 14, y + 20, x + 42, y + 23], fill=accent)
        draw.rectangle([x + 14, y + h - 16, x + w - 14, y + h - 15], fill=_hex(theme["line"]))

    if _is_light(bg):
        draw.rectangle([x, y, x + w, y + h], outline="#334155", width=1)

    draw.text((x + 14, y + 12), "TalabaAI", font=_font(8, True), fill=sub)
    draw.text((x + 14, y + 82), name, font=_font(18, True), fill=fg)
    draw.text((x + 14, y + 108), "PPTX", font=_font(8, True), fill=sub)
    draw.text((x + w - 12, y + h - 12), "2026", font=_font(7), fill=sub, anchor="rs")


def _mini_content_slide(
    draw: ImageDraw.ImageDraw, x: int, y: int, theme: dict, heading: str, lang: str
):
    w, h = MINI_W, MINI_H
    accent = _hex(theme["accent"])
    bg = _hex(theme["content_bg"])
    heading_color = _hex(theme["heading"])
    body = _hex(theme["body"])
    line = _hex(theme["line"])
    card = _hex(theme["card"])
    card_alt = _hex(theme["card_alt"])
    layout = theme["layout"]

    draw.rectangle([x, y, x + w, y + h], fill=bg)

    if layout in ("bar", "corner"):
        draw.rectangle([x, y, x + 5, y + h], fill=accent)
    elif layout == "top":
        draw.rectangle([x, y, x + w, y + 5], fill=accent)
    elif layout == "block":
        draw.rectangle([x + w - 7, y, x + w, y + h], fill=accent)
        draw.rectangle([x, y, x + 2, y + h], fill=card_alt)
    elif layout == "frame":
        draw.rectangle([x + 5, y + 5, x + w - 5, y + h - 5], outline=line, width=1)
        draw.rectangle([x + 5, y + 5, x + 25, y + 7], fill=accent)
    else:  # minimal
        draw.rectangle([x + w - 20, y + 11, x + w - 12, y + 19], fill=accent)

    if _is_light(bg):
        draw.rectangle([x, y, x + w, y + h], outline="#334155", width=1)

    draw.text((x + 14, y + 14), heading, font=_font(11, True), fill=heading_color)
    draw.rectangle([x + 14, y + 33, x + w - 14, y + 34], fill=line)

    gap = 6
    card_w = (w - 28 - gap) / 2
    card_h = (h - 46 - gap) / 2
    for index in range(4):
        row, col = divmod(index, 2)
        left = x + 14 + col * (card_w + gap)
        top = y + 42 + row * (card_h + gap)
        fill = card if index % 2 == 0 else card_alt
        draw.rounded_rectangle([left, top, left + card_w, top + card_h], radius=3, fill=fill)
        draw.rectangle([left, top, left + 2, top + card_h], fill=accent)
        mid = top + card_h / 2
        if index == 3:
            text = AI_BADGE.get(lang, "AI layout")
            draw.text((left + 8, mid - 5), text, font=_font(7, True), fill=accent)
        else:
            draw.rectangle([left + 8, mid - 1, left + card_w - 8, mid + 1], fill=body)


def _cell(draw: ImageDraw.ImageDraw, x: int, y: int, theme: dict, key: str, lang: str):
    _mini_title_slide(draw, x, y, theme, THEME_NAMES[lang][key])
    _mini_content_slide(
        draw,
        x + MINI_W + MINI_GAP,
        y,
        theme,
        CONTENT_HEADING[lang],
        lang,
    )

    label_y = y + MINI_H + 16
    draw.text((x, label_y), THEME_NAMES[lang][key], font=_font(25, True), fill=TITLE_COLOR)
    draw.text((x, label_y + 34), THEME_DESCRIPTIONS[lang][key], font=_font(16), fill=SUBTITLE_COLOR)
    draw.text((x, label_y + 60), LAYOUT_CHIPS[lang], font=_font(13), fill=MUTED_COLOR)


def _render(lang: str) -> bytes:
    lang = lang if lang in HEADER else "uz"
    title, subtitle = HEADER[lang]

    image = Image.new("RGB", (CANVAS_W, CANVAS_H), BG)
    draw = ImageDraw.Draw(image)

    draw.text((MARGIN_X, 34), title, font=_font(44, True), fill=TITLE_COLOR)
    draw.text((MARGIN_X, 96), subtitle, font=_font(19), fill=SUBTITLE_COLOR)
    draw.rectangle([MARGIN_X, 134, CANVAS_W - MARGIN_X, 135], fill=DIVIDER)

    for index, key in enumerate(THEME_ORDER):
        row, col = divmod(index, 3)
        x = MARGIN_X + col * (CELL_W + GAP_X)
        y = START_Y + row * (CELL_H + GAP_Y)
        _cell(draw, x, y, THEMES[key], key, lang)

    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def theme_preview(lang: str) -> BytesIO:
    """Til bo'yicha shablonlar rasmini qaytaradi (keshlangan)."""
    code = lang if lang in HEADER else "uz"
    if code not in _cache:
        _cache[code] = _render(code)
    return BytesIO(_cache[code])
