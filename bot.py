"""TalabaAI — talabalar uchun AI yordamchi Telegram bot."""
import asyncio
import html
import io
import json
import logging
import time
from collections import defaultdict, deque

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatAction, ParseMode, PollType
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from storage import SqliteStorage
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    PollAnswer,
    ReplyKeyboardMarkup,
)

import ai
import config
import db
import docgen
import files
import keepalive
import previews
import slidegen
from i18n import LANG_LABELS, LANGS, TEXTS, t

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
log = logging.getLogger("talabaai")

router = Dispatcher(storage=SqliteStorage(config.DB_PATH))


# ---------------------------------------------------------------------------
# Holatlar (FSM)
# ---------------------------------------------------------------------------

class Work(StatesGroup):
    topic = State()


class Slides(StatesGroup):
    theme = State()
    topic = State()
    count = State()


class Translate(StatesGroup):
    text = State()
    lang = State()


class Quiz(StatesGroup):
    source = State()
    time = State()
    play = State()


class Help(StatesGroup):
    question = State()


class Profile(StatesGroup):
    name = State()
    group = State()
    university = State()
    teacher = State()


# ---------------------------------------------------------------------------
# Klaviaturalar
# ---------------------------------------------------------------------------

MENU_ACTIONS: dict[str, str] = {}
for _code in LANGS:
    for _action in (
        "chat", "mustaqil", "diplom", "slides", "referat", "translate", "quiz", "lang", "profile", "help",
    ):
        MENU_ACTIONS[TEXTS[_code][f"btn_{_action}"]] = _action


def main_keyboard(lang: str) -> ReplyKeyboardMarkup:
    texts = TEXTS.get(lang, TEXTS["uz"])
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=texts["btn_chat"]), KeyboardButton(text=texts["btn_mustaqil"])],
            [KeyboardButton(text=texts["btn_diplom"]), KeyboardButton(text=texts["btn_slides"])],
            [KeyboardButton(text=texts["btn_referat"]), KeyboardButton(text=texts["btn_translate"])],
            [KeyboardButton(text=texts["btn_profile"]), KeyboardButton(text=texts["btn_lang"])],
            [KeyboardButton(text=texts["btn_quiz"]), KeyboardButton(text=texts["btn_help"])],
        ],
        resize_keyboard=True,
        input_field_placeholder="TalabaAI…",
    )


def language_keyboard(current: str | None = None) -> InlineKeyboardMarkup:
    buttons = []
    for code in LANGS:
        label = LANG_LABELS[code]
        if code == current:
            label += " ✅"
        buttons.append(
            InlineKeyboardButton(text=label, callback_data=f"lang:{code}")
        )
    return InlineKeyboardMarkup(inline_keyboard=[[button] for button in buttons])


def slide_count_keyboard() -> InlineKeyboardMarkup:
    counts = [8, 10, 12, 15]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=str(c), callback_data=f"slides:{c}") for c in counts]
        ]
    )


def theme_keyboard(lang: str) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(
            text=t(lang, f"theme_{key}"),
            callback_data=f"theme:{key}",
        )
        for key in slidegen.THEME_ORDER
    ]
    rows = [buttons[index:index + 2] for index in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def translate_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=LANG_LABELS[code], callback_data=f"tr:{code}")]
            for code in LANGS
        ]
    )


def profile_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "profile_edit"), callback_data="profile:edit")]
        ]
    )


# ---------------------------------------------------------------------------
# Yordamchi funksiyalar
# ---------------------------------------------------------------------------

rate_buckets: dict[int, deque] = defaultdict(deque)

# Guruh natijalari: chat_id -> user_id -> {"name", "score", "answered"}
group_scores: dict[int, dict[int, dict]] = defaultdict(dict)
# Telegram quiz-polli metama'lumotlari: poll_id -> {...}
poll_meta: dict[str, dict] = {}
# Bitta savol vaqti uchun timer: (chat_id, user_id) -> asyncio.Task
quiz_timers: dict[tuple[int, int], asyncio.Task] = {}


def rate_ok(user_id: int) -> bool:
    now = time.time()
    bucket = rate_buckets[user_id]
    while bucket and now - bucket[0] > 3600:
        bucket.popleft()
    if len(bucket) >= config.RATE_LIMIT_PER_HOUR:
        return False
    bucket.append(now)
    return True


def get_lang(user_id: int) -> str:
    user = db.get_user(user_id)
    return (user or {}).get("lang") or "uz"


def split_text(text: str, limit: int = 3800) -> list[str]:
    chunks: list[str] = []
    while text:
        if len(text) <= limit:
            chunks.append(text)
            break
        cut = text.rfind("\n", 0, limit)
        if cut < limit * 0.4:
            cut = text.rfind(" ", 0, limit)
        if cut <= 0:
            cut = limit
        chunks.append(text[:cut])
        text = text[cut:].lstrip()
    return chunks or [""]


async def send_long(message: Message, text: str) -> None:
    text = (text or "").strip()
    if not text:
        text = "…"
    for chunk in split_text(text):
        await message.answer(chunk, parse_mode=None)


async def keep_typing(bot: Bot, chat_id: int, action: str = ChatAction.TYPING):
    try:
        while True:
            await bot.send_chat_action(chat_id, action)
            await asyncio.sleep(4)
    except asyncio.CancelledError:
        raise
    except Exception:  # chat action xatosi muhim emas
        log.debug("send_chat_action failed", exc_info=True)


async def safe_edit(message: Message, text: str) -> None:
    try:
        await message.edit_text(text)
    except TelegramBadRequest:
        try:
            await message.answer(text)
        except Exception:
            pass


async def safe_delete(message: Message) -> None:
    try:
        await message.delete()
    except Exception:
        pass


def profile_is_complete(user: dict | None) -> bool:
    return bool(
        user
        and user.get("name")
        and user.get("group_name")
        and user.get("university")
        and user.get("teacher")
    )


def profile_summary(lang: str, user: dict) -> str:
    rows = [
        ("👤", user.get("name")),
        ("🎓", user.get("group_name")),
        ("🏛", user.get("university")),
        ("👨‍🏫", user.get("teacher")),
    ]
    lines = [t(lang, "profile_title"), ""]
    lines += [f"{icon} {html.escape(value)}" for icon, value in rows if value]
    return "\n".join(lines)


async def start_profile(message: Message, state: FSMContext, lang: str) -> None:
    await state.set_state(Profile.name)
    await message.answer(t(lang, "profile_missing"))
    await message.answer(t(lang, "ask_name"))


async def check_ai_ready(message: Message, lang: str) -> bool:
    if not config.ANTHROPIC_API_KEY:
        await message.answer(t(lang, "no_key"))
        return False
    return True


def ai_error_text(lang: str, exc: ai.AIError) -> str:
    if exc.missing_key:
        return t(lang, "no_key")
    if exc.no_credits:
        return t(lang, "no_credits")
    return t(lang, "error")


async def check_rate(message: Message, lang: str) -> bool:
    if not rate_ok(message.from_user.id):
        await message.answer(t(lang, "rate_limited", limit=config.RATE_LIMIT_PER_HOUR))
        return False
    return True


async def start_help(message: Message, state: FSMContext, lang: str) -> None:
    await state.set_state(Help.question)
    await message.answer(t(lang, "help"), reply_markup=main_keyboard(lang))
    await message.answer(t(lang, "help_ask"), reply_markup=main_keyboard(lang))


def quiz_time_keyboard() -> InlineKeyboardMarkup:
    seconds_options = (10, 15, 20, 25, 30, 35, 40, 45)
    rows = [
        [InlineKeyboardButton(text=f"{seconds} s", callback_data=f"quiztime:{seconds}") for seconds in seconds_options[:4]],
        [InlineKeyboardButton(text=f"{seconds} s", callback_data=f"quiztime:{seconds}") for seconds in seconds_options[4:]],
        [InlineKeyboardButton(text="∞", callback_data="quiztime:0")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ---------------------------------------------------------------------------
# Buyruqlar
# ---------------------------------------------------------------------------

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id
    db.create_user(user_id)
    lang = get_lang(user_id)
    await message.answer(
        t(lang, "choose_lang"),
        reply_markup=language_keyboard(lang),
    )


@router.message(Command("quiz"))
async def cmd_quiz(message: Message, state: FSMContext) -> None:
    await state.clear()
    lang = get_lang(message.from_user.id)
    await state.set_state(Quiz.source)
    await message.answer(t(lang, "quiz_ask"), reply_markup=main_keyboard(lang))


@router.message(Command("lang"))
async def cmd_lang(message: Message, state: FSMContext) -> None:
    await state.clear()
    lang = get_lang(message.from_user.id)
    await message.answer(
        t(lang, "choose_lang"),
        reply_markup=language_keyboard(lang),
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext) -> None:
    await state.clear()
    lang = get_lang(message.from_user.id)
    user = db.get_user(message.from_user.id) or {}
    name = user.get("name") or message.from_user.first_name or ""
    await message.answer(
        t(lang, "welcome", name=html.escape(name)),
        reply_markup=main_keyboard(lang),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext) -> None:
    await start_help(message, state, get_lang(message.from_user.id))


@router.message(Command("reset"))
async def cmd_reset(message: Message, state: FSMContext) -> None:
    await state.clear()
    db.clear_history(message.from_user.id)
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "reset_ok"), reply_markup=main_keyboard(lang))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "cancelled"), reply_markup=main_keyboard(lang))


@router.message(Command("profile"))
async def cmd_profile(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    user = db.get_user(message.from_user.id)
    if profile_is_complete(user):
        await message.answer(profile_summary(lang, user), reply_markup=profile_keyboard(lang))
    else:
        await start_profile(message, state, lang)


# ---------------------------------------------------------------------------
# Menyu (FSM holatlaridan oldin ishlaydi, shunda foydalanuvchi tiqilib qolmaydi)
# ---------------------------------------------------------------------------

@router.message(F.text.in_(tuple(MENU_ACTIONS)))
async def on_menu(message: Message, state: FSMContext) -> None:
    action = MENU_ACTIONS[message.text]
    await state.clear()
    user_id = message.from_user.id
    db.create_user(user_id)
    lang = get_lang(user_id)

    if action == "chat":
        await message.answer(t(lang, "chat_mode"), reply_markup=main_keyboard(lang))
    elif action in ("mustaqil", "diplom", "referat"):
        await state.set_state(Work.topic)
        await state.update_data(doc_type=action)
        await message.answer(t(lang, f"ask_{action}"), reply_markup=main_keyboard(lang))
    elif action == "slides":
        await state.set_state(Slides.theme)
        caption = t(lang, "slides_choose_theme")
        keyboard = theme_keyboard(lang)
        try:
            await message.answer_photo(
                BufferedInputFile(previews.theme_preview(lang).getvalue(), filename="styles.png"),
                caption=caption,
                reply_markup=keyboard,
            )
        except Exception:
            log.exception("Theme preview image failed")
            await message.answer(caption, reply_markup=keyboard)
    elif action == "translate":
        await state.set_state(Translate.text)
        await message.answer(t(lang, "translate_ask"), reply_markup=main_keyboard(lang))
    elif action == "lang":
        await message.answer(
            t(lang, "choose_lang"),
            reply_markup=language_keyboard(lang),
        )
    elif action == "profile":
        user = db.get_user(user_id)
        if profile_is_complete(user):
            await message.answer(profile_summary(lang, user), reply_markup=profile_keyboard(lang))
        else:
            await start_profile(message, state, lang)
    elif action == "help":
        await start_help(message, state, lang)
    elif action == "quiz":
        await state.set_state(Quiz.source)
        await message.answer(t(lang, "quiz_ask"), reply_markup=main_keyboard(lang))


# ---------------------------------------------------------------------------
# Language va profil callbacklari
# ---------------------------------------------------------------------------

@router.callback_query(F.data.startswith("lang:"))
async def cb_lang(callback: CallbackQuery, state: FSMContext) -> None:
    code = callback.data.split(":", 1)[1]
    if code not in LANGS:
        await callback.answer()
        return
    db.set_lang(callback.from_user.id, code)
    await state.clear()
    await callback.answer(t(code, "lang_set"))
    if callback.message:
        user = db.get_user(callback.from_user.id) or {}
        name = user.get("name") or callback.from_user.first_name or ""
        await safe_edit(callback.message, t(code, "lang_set"))
        await callback.message.answer(
            t(code, "welcome", name=html.escape(name)),
            reply_markup=main_keyboard(code),
        )


@router.callback_query(F.data == "profile:edit")
async def cb_profile_edit(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_lang(callback.from_user.id)
    await callback.answer()
    if callback.message:
        await start_profile(callback.message, state, lang)


@router.message(Profile.name, F.text)
async def profile_name(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    await state.update_data(name=message.text.strip())
    await state.set_state(Profile.group)
    await message.answer(t(lang, "ask_group"))


@router.message(Profile.name)
async def profile_name_invalid(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "profile_need_name"))


@router.message(Profile.group, F.text)
async def profile_group(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    await state.update_data(group_name=message.text.strip())
    await state.set_state(Profile.university)
    await message.answer(t(lang, "ask_uni"))


@router.message(Profile.university, F.text)
async def profile_university(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    await state.update_data(university=message.text.strip())
    await state.set_state(Profile.teacher)
    await message.answer(t(lang, "ask_teacher"))


@router.message(Profile.teacher, F.text)
async def profile_teacher(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    await state.update_data(teacher=message.text.strip())
    data = await state.get_data()
    await state.clear()
    db.update_profile(
        message.from_user.id,
        name=data.get("name"),
        group_name=data.get("group_name"),
        university=data.get("university"),
        teacher=data.get("teacher"),
    )
    user = db.get_user(message.from_user.id) or {}
    await message.answer(t(lang, "profile_saved"))
    await message.answer(profile_summary(lang, user), reply_markup=main_keyboard(lang))


# ---------------------------------------------------------------------------
# Hujjat yaratish
# ---------------------------------------------------------------------------

async def generate_doc_flow(message: Message, doc_type: str, topic: str, lang: str) -> None:
    if not await check_ai_ready(message, lang) or not await check_rate(message, lang):
        return

    status = await message.answer(t(lang, "thinking"))
    typing_task = asyncio.create_task(
        keep_typing(message.bot, message.chat.id, ChatAction.UPLOAD_DOCUMENT)
    )
    try:
        profile = db.get_user(message.from_user.id) or {}
        data = await ai.generate_document(doc_type, topic, lang, profile)
        buffer, filename = docgen.build_docx(data, profile, doc_type, lang)
        caption = t(lang, "doc_ready")
        if data.get("title"):
            caption += f"\n\n📌 {html.escape(str(data['title'])[:800])}"
        await message.answer_document(
            BufferedInputFile(buffer.getvalue(), filename=filename),
            caption=caption,
        )
        await safe_delete(status)
    except ai.AIError as exc:
        log.warning("Document generation failed: %s", exc)
        await safe_edit(status, ai_error_text(lang, exc))
    except Exception:
        log.exception("Document generation crashed")
        await safe_edit(status, t(lang, "error"))
    finally:
        typing_task.cancel()


@router.message(Work.topic, F.text)
async def work_topic(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    data = await state.get_data()
    doc_type = data.get("doc_type", "mustaqil")
    topic = message.text.strip()
    await state.clear()
    if len(topic) < 3:
        await message.answer(t(lang, "no_text"))
        return
    await generate_doc_flow(message, doc_type, topic, lang)


@router.message(Work.topic)
async def work_topic_invalid(message: Message) -> None:
    await message.answer(t(get_lang(message.from_user.id), "no_text"))


# ---------------------------------------------------------------------------
# Slaydlar
# ---------------------------------------------------------------------------

async def generate_slides_flow(
    message: Message,
    topic: str,
    count: int,
    lang: str,
    theme: str = slidegen.DEFAULT_THEME,
) -> None:
    if not await check_ai_ready(message, lang) or not await check_rate(message, lang):
        return

    status = await message.answer(t(lang, "thinking"))
    typing_task = asyncio.create_task(
        keep_typing(message.bot, message.chat.id, ChatAction.UPLOAD_DOCUMENT)
    )
    try:
        data = await ai.generate_slides(topic, count, lang)
        buffer, filename = slidegen.build_pptx(data, lang, topic, theme)
        theme_name = t(lang, f"theme_{theme}")
        caption = (
            t(lang, "slides_ready")
            + "\n\n"
            + t(lang, "theme_label", theme=theme_name)
            + "\n"
            + t(lang, "slides_auto")
        )
        if data.get("title"):
            caption += f"\n📌 {html.escape(str(data['title'])[:800])}"
        await message.answer_document(
            BufferedInputFile(buffer.getvalue(), filename=filename),
            caption=caption,
        )
        await safe_delete(status)
    except ai.AIError as exc:
        log.warning("Slide generation failed: %s", exc)
        await safe_edit(status, ai_error_text(lang, exc))
    except Exception:
        log.exception("Slide generation crashed")
        await safe_edit(status, t(lang, "error"))
    finally:
        typing_task.cancel()


@router.callback_query(F.data.startswith("theme:"))
async def cb_theme(callback: CallbackQuery, state: FSMContext) -> None:
    key = callback.data.split(":", 1)[1]
    lang = get_lang(callback.from_user.id)
    if key not in slidegen.THEMES:
        await callback.answer()
        return

    theme_name = t(lang, f"theme_{key}")
    await state.set_state(Slides.topic)
    await state.update_data(theme=key)
    await callback.answer(theme_name)

    if not callback.message:
        return
    text = t(lang, "theme_selected", theme=theme_name)
    try:
        if callback.message.photo:
            await callback.message.edit_caption(caption=text)
        else:
            await callback.message.edit_text(text)
    except TelegramBadRequest:
        await callback.message.answer(text)


@router.message(Slides.topic, F.text)
async def slides_topic(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    topic = message.text.strip()
    if len(topic) < 3:
        await message.answer(t(lang, "no_text"))
        return
    await state.update_data(topic=topic)
    await state.set_state(Slides.count)
    data = await state.get_data()
    theme = data.get("theme") or slidegen.DEFAULT_THEME
    theme_name = t(lang, f"theme_{theme}")
    prompt = t(lang, "ask_slide_count") + "\n\n" + t(lang, "theme_label", theme=theme_name)
    await message.answer(prompt, reply_markup=slide_count_keyboard())


@router.message(Slides.topic)
async def slides_topic_invalid(message: Message) -> None:
    await message.answer(t(get_lang(message.from_user.id), "no_text"))


@router.message(Slides.theme)
async def slides_theme_invalid(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "theme_pick_hint"), reply_markup=theme_keyboard(lang))


@router.message(Slides.count, F.text)
async def slides_count_text(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    digits = "".join(ch for ch in message.text if ch.isdigit())
    count = int(digits) if digits else 0
    if not 3 <= count <= 30:
        await message.answer(t(lang, "ask_slide_count"), reply_markup=slide_count_keyboard())
        return
    data = await state.get_data()
    topic = data.get("topic")
    theme = data.get("theme") or slidegen.DEFAULT_THEME
    await state.clear()
    if not topic:
        return
    await generate_slides_flow(message, topic, count, lang, theme)


@router.callback_query(F.data.startswith("slides:"), Slides.count)
async def cb_slides_count(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_lang(callback.from_user.id)
    try:
        count = int(callback.data.split(":", 1)[1])
    except ValueError:
        await callback.answer()
        return
    data = await state.get_data()
    topic = data.get("topic")
    theme = data.get("theme") or slidegen.DEFAULT_THEME
    await state.clear()
    await callback.answer()
    if not topic:
        return
    if callback.message:
        theme_name = t(lang, f"theme_{theme}")
        await safe_edit(
            callback.message,
            f"{t(lang, 'theme_label', theme=theme_name)}\n📊 {html.escape(topic)} · {count}",
        )
        await generate_slides_flow(callback.message, topic, count, lang, theme)


# ---------------------------------------------------------------------------
# AI yordam rejimi
# ---------------------------------------------------------------------------

@router.message(Help.question, F.text)
async def help_question(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    question = message.text.strip()
    if not question:
        await message.answer(t(lang, "no_text"))
        return
    if not await check_ai_ready(message, lang) or not await check_rate(message, lang):
        return

    typing_task = asyncio.create_task(keep_typing(message.bot, message.chat.id, ChatAction.TYPING))
    try:
        reply = await ai.help_answer(lang, question)
        await send_long(message, reply)
    except ai.AIError as exc:
        await message.answer(ai_error_text(lang, exc))
        await message.answer(t(lang, "help"), parse_mode="HTML", reply_markup=main_keyboard(lang))
    except Exception:
        log.exception("Help failed")
        await message.answer(t(lang, "error"))
    finally:
        typing_task.cancel()


@router.message(Help.question)
async def help_question_invalid(message: Message) -> None:
    await message.answer(t(get_lang(message.from_user.id), "help_ask"))


# ---------------------------------------------------------------------------
# Quiz bot
# ---------------------------------------------------------------------------

async def _quiz_ask_time(
    message: Message,
    state: FSMContext,
    lang: str,
    material: str | None = None,
    questions: list[dict] | None = None,
) -> None:
    if material is not None:
        await state.update_data(material=material, questions=None)
    if questions is not None:
        await state.update_data(material="", questions=questions)
    await state.set_state(Quiz.time)
    await message.answer(t(lang, "quiz_time"), reply_markup=quiz_time_keyboard())


@router.message(Quiz.source, F.text)
async def quiz_source_text(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    material = message.text.strip()
    if len(material) < 5:
        await message.answer(t(lang, "quiz_too_short"))
        return
    await _quiz_ask_time(message, state, lang, material=material)


@router.message(Quiz.source, F.document)
async def quiz_source_document(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    document = message.document
    name = document.file_name or "file"
    if document.file_size and document.file_size > 20 * 1024 * 1024:
        await message.answer(t(lang, "file_too_big"))
        return
    buffer = io.BytesIO()
    try:
        await message.bot.download(document, destination=buffer)
    except Exception:
        log.exception("Quiz document download failed")
        await message.answer(t(lang, "error"))
        return
    if name.lower().endswith(".json"):
        try:
            questions = ai.parse_quiz_json(buffer.getvalue().decode("utf-8", errors="replace"))
        except (ValueError, json.JSONDecodeError):
            await message.answer(t(lang, "unsupported_file"))
            return
        await _quiz_ask_time(message, state, lang, questions=questions)
        return
    try:
        text = files.extract_text(name, buffer.getvalue(), max_chars=10_000_000)
    except ValueError:
        await message.answer(t(lang, "unsupported_file"))
        return
    except Exception:
        log.exception("Quiz document parsing failed")
        await message.answer(t(lang, "file_empty"))
        return
    if not text.strip():
        await message.answer(t(lang, "file_empty"))
        return
    await _quiz_ask_time(message, state, lang, material=text)


@router.message(Help.question, F.document)
async def help_document_as_quiz(message: Message, state: FSMContext) -> None:
    """Test fayli yuborilsa, Help holatida ham Quiz oqimiga o'tkazish."""
    await quiz_source_document(message, state)


@router.message(Quiz.source, F.photo)
async def quiz_source_photo(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    if not await check_ai_ready(message, lang):
        return
    buffer = io.BytesIO()
    try:
        await message.bot.download(message.photo[-1], destination=buffer)
    except Exception:
        log.exception("Quiz photo download failed")
        await message.answer(t(lang, "error"))
        return
    media_type, data_b64 = ai.image_payload(buffer.getvalue(), "image/jpeg")
    try:
        text = await ai.transcribe_image(media_type, data_b64, lang)
    except ai.AIError as exc:
        await message.answer(ai_error_text(lang, exc))
        return
    if not text.strip():
        await message.answer(t(lang, "file_empty"))
        return
    await _quiz_ask_time(message, state, lang, material=text)


@router.message(Quiz.source)
async def quiz_source_invalid(message: Message) -> None:
    await message.answer(t(get_lang(message.from_user.id), "quiz_ask"))


@router.message(F.document)
async def quiz_document_fallback(message: Message, state: FSMContext) -> None:
    """Quiz oynasida state yo'qolsa ham hujjatni test sifatida qabul qiladi."""
    current_state = await state.get_state()
    name = (message.document.file_name or "").lower()
    quiz_extensions = (".pdf", ".docx", ".txt", ".json")

    if current_state == Help.question.state or name.endswith(quiz_extensions):
        await quiz_source_document(message, state)
        return

    if current_state is None:
        await chat_document(message)


def quiz_to_markdown(questions: list[dict]) -> str:
    lines: list[str] = []
    for index, question in enumerate(questions, start=1):
        lines.append(f"{index}. {question['question']}")
        for option_index, option in enumerate(question["options"]):
            mark = "✅" if option_index == question["correct_index"] else "  "
            letter = chr(ord("A") + option_index)
            lines.append(f"   {mark} {letter}) {option}")
        if question["explanation"]:
            lines.append(f"   💡 {question['explanation']}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


async def _share_quiz(message: Message, lang: str, questions: list[dict]) -> None:
    payload = {"questions": questions}
    json_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    md_bytes = quiz_to_markdown(questions).encode("utf-8")
    await message.answer_document(
        BufferedInputFile(json_bytes, filename="quiz.json"),
        caption=t(lang, "quiz_share"),
    )
    await message.answer_document(
        BufferedInputFile(md_bytes, filename="quiz.md"),
        caption=t(lang, "quiz_edit_hint"),
    )


async def generate_quiz_flow(
    message: Message,
    lang: str,
    material: str,
    per_question: int,
    state: FSMContext,
    questions: list[dict] | None = None,
) -> None:
    await state.clear()

    status = await message.answer(t(lang, "quiz_generating"))
    typing_task = asyncio.create_task(
        keep_typing(message.bot, message.chat.id, ChatAction.TYPING)
    )
    try:
        if questions is None:
            if not await check_ai_ready(message, lang) or not await check_rate(message, lang):
                await safe_delete(status)
                return
            questions = await ai.generate_quiz(lang, material, None)

        await safe_delete(status)
        await message.answer(t(lang, "quiz_ready", count=len(questions)))

        # Ulashish uchun tayyor fayllar
        await _share_quiz(message, lang, questions)

        # Test rejimi: to'g'ri javob yashirin, javobdan keyin izoh + score
        await state.set_state(Quiz.play)
        await state.update_data(
            questions=questions,
            per_question=per_question,
            index=0,
            score=0,
            total=len(questions),
            lang=lang,
        )
        await message.answer(
            t(lang, "quiz_start"),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text=t(lang, "quiz_start_btn"), callback_data="quizstart")],
                ]
            ),
        )
    except ai.AIError as exc:
        await safe_edit(status, ai_error_text(lang, exc))
    except Exception:
        log.exception("Quiz generation crashed")
        await safe_edit(status, t(lang, "error"))
    finally:
        typing_task.cancel()


def _user_name(user) -> str:
    if user is None:
        return "unknown"
    name = (getattr(user, "full_name", None) or getattr(user, "first_name", None) or "").strip()
    username = getattr(user, "username", None)
    if username:
        name = f"{name} @{username}" if name else f"@{username}"
    return name or str(getattr(user, "id", "unknown"))


def _record_group_answer(chat_id: int, user, is_correct: bool) -> None:
    user_id = int(getattr(user, "id", 0) or 0)
    if not chat_id or not user_id:
        return
    name = _user_name(user)
    db.record_group_answer(chat_id, user_id, name, is_correct)
    row = group_scores[chat_id].setdefault(
        user_id, {"name": name, "score": 0, "answered": 0}
    )
    row["name"] = name
    row["answered"] = int(row.get("answered", 0)) + 1
    if is_correct:
        row["score"] = int(row.get("score", 0)) + 1


async def _send_polls_to_chat(
    bot: Bot,
    chat_id: int | str,
    lang: str,
    questions: list[dict],
    per_question: int,
) -> None:
    open_period = per_question if per_question and per_question > 0 else None
    for index, question in enumerate(questions, start=1):
        explanation = question["explanation"] or None
        sent = await bot.send_poll(
            chat_id=chat_id,
            question=f"{index}. {question['question']}"[:300],
            options=question["options"],
            type=PollType.QUIZ,
            correct_option_id=question["correct_index"],
            explanation=explanation,
            is_anonymous=False,
            allows_multiple_answers=False,
            open_period=open_period,
        )
        poll_id = sent.poll.id if sent.poll else None
        if poll_id:
            poll_meta[poll_id] = {
                "chat_id": sent.chat.id,
                "correct_index": question["correct_index"],
                "index": index,
                "total": len(questions),
            }
            db.set_poll_meta(
                poll_id,
                sent.chat.id,
                int(question["correct_index"]),
                index,
                len(questions),
            )


async def _send_quiz_polls(
    message: Message, lang: str, questions: list[dict], per_question: int
) -> None:
    await _send_polls_to_chat(
        message.bot, message.chat.id, lang, questions, per_question
    )


def _timer_key(chat_id: int, user_id: int) -> tuple[int, int]:
    return (int(chat_id or 0), int(user_id or 0))


def _cancel_timer(key: tuple[int, int]) -> None:
    task = quiz_timers.pop(key, None)
    if task is not None and not task.done():
        task.cancel()


def _answered_keyboard(question: dict, correct_index: int, chosen: int | None) -> InlineKeyboardMarkup:
    rows = []
    for option_index, option in enumerate(question["options"]):
        label = str(option)
        if option_index == correct_index:
            label = "✅ " + label
        if chosen is not None and option_index == chosen and option_index != correct_index:
            label = "🔴 ❌ " + label
        rows.append([InlineKeyboardButton(text=label[:100], callback_data="quizanswered")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _advance_to_next(
    message: Message, lang: str, state: FSMContext, key: tuple[int, int],
    current_index: int, total: int, user=None,
) -> None:
    data = await state.get_data()
    if int(data.get("index") or 0) != current_index:
        return

    score = int(data.get("score") or 0)
    next_index = current_index + 1
    if next_index >= total:
        _cancel_timer(key)
        await state.clear()
        await message.answer(t(lang, "quiz_score", score=score, total=total), reply_markup=main_keyboard(lang))
        return

    await state.update_data(index=next_index, waiting=True, answered_current=False)
    new_data = await state.get_data()
    await _send_current_question(message, lang, new_data, state=state, key=key, user=user)


async def _timeout_advance(
    message: Message, lang: str, state: FSMContext, key: tuple[int, int],
    current_index: int, total: int, per_question: int, user,
) -> None:
    try:
        await asyncio.sleep(per_question)
        data = await state.get_data()
        if not data or int(data.get("index") or 0) != current_index:
            return
        if int(data.get("total") or total or 1) != total:
            return

        # Vaqt tugadi. Agar javob bermagan bo'lsa ham keyingisiga o'tadi.
        answered_current = bool(data.get("answered_current"))
        score = int(data.get("score") or 0)
        if not answered_current:
            await message.answer(t(lang, "quiz_timeout"))
            chat_type = str(getattr(message.chat, "type", ""))
            if chat_type in ("group", "supergroup"):
                _record_group_answer(message.chat.id, user, False)

        await message.answer(t(lang, "quiz_next"))

        next_index = current_index + 1
        if next_index >= total:
            _cancel_timer(key)
            await state.clear()
            await message.answer(t(lang, "quiz_score", score=score, total=total), reply_markup=main_keyboard(lang))
            return

        await state.update_data(index=next_index, waiting=True, answered_current=False)
        new_data = await state.get_data()
        await _send_current_question(message, lang, new_data, state=state, key=key, user=user)
    except asyncio.CancelledError:
        raise
    except Exception:
        log.exception("Quiz timeout advance failed")
    finally:
        quiz_timers.pop(key, None)


async def _send_current_question(
    message: Message, lang: str, data: dict,
    state: FSMContext | None = None, key: tuple[int, int] | None = None, user=None,
) -> None:
    questions = data.get("questions") or []
    index = int(data.get("index") or 0)
    total = int(data.get("total") or len(questions) or 1)
    if not questions or index >= total:
        return
    question = questions[index]
    per_question = int(data.get("per_question") or 0)
    header = f"{index + 1}/{total}"
    if per_question and per_question > 0:
        header += f"  ⏱️ {per_question}s"
    text = f"<b>{header}</b>\n\n{html.escape(str(question['question']))}"
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=str(option)[:100], callback_data=f"quizans:{index}:{option_index}")]
            for option_index, option in enumerate(question["options"])
        ]
    )
    await message.answer(text, reply_markup=keyboard)

    if state is None or key is None:
        return
    _cancel_timer(key)
    await state.update_data(waiting=True, answered_current=False)
    if per_question and per_question > 0:
        task = asyncio.create_task(
            _timeout_advance(
                message, lang, state, key, index, total, per_question, user
            )
        )
        quiz_timers[key] = task


@router.callback_query(F.data == "quizstart", Quiz.play)
async def quiz_start_cb(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_lang(callback.from_user.id)
    await callback.answer()
    await state.update_data(index=0, score=0, answered_current=False, waiting=True)
    data = await state.get_data()
    if callback.message:
        key = _timer_key(callback.message.chat.id, callback.from_user.id)
        _cancel_timer(key)
        await _send_current_question(
            callback.message, lang, data, state=state, key=key, user=callback.from_user
        )


@router.callback_query(F.data == "quizanswered", Quiz.play)
async def quiz_answered_cb(callback: CallbackQuery) -> None:
    await callback.answer()


@router.callback_query(F.data.startswith("quizans:"), Quiz.play)
async def quiz_answer_cb(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_lang(callback.from_user.id)
    try:
        _, question_index, option_index = callback.data.split(":", 2)
        question_index = int(question_index)
        option_index = int(option_index)
    except (ValueError, AttributeError):
        await callback.answer()
        return

    data = await state.get_data()
    questions = data.get("questions") or []
    total = int(data.get("total") or len(questions) or 1)
    score = int(data.get("score") or 0)
    current_index = int(data.get("index") or 0)
    per_question = int(data.get("per_question") or 0)

    if question_index != current_index or question_index >= len(questions):
        await callback.answer(t(lang, "quiz_already"))
        return
    if data.get("answered_current"):
        await callback.answer(t(lang, "quiz_already"))
        return

    question = questions[question_index]
    is_correct = option_index == question["correct_index"]
    if is_correct:
        score += 1

    await callback.answer(t(lang, "quiz_correct") if is_correct else t(lang, "quiz_wrong"))

    if callback.message:
        chat_type = str(getattr(callback.message.chat, "type", ""))
        if chat_type in ("group", "supergroup"):
            _record_group_answer(callback.message.chat.id, callback.from_user, is_correct)

        correct_option = question["options"][question["correct_index"]]
        explanation = question.get("explanation") or ""
        result_text = (
            ("✅ " + t(lang, "quiz_correct") + "\n" if is_correct else "❌ " + t(lang, "quiz_wrong") + "\n")
            + f"{t(lang, 'quiz_correct_answer')} <b>{html.escape(str(correct_option))}</b>"
        )
        if explanation:
            result_text += f"\n💡 {html.escape(str(explanation))}"
        await callback.message.answer(result_text)

        # Tanlangan variantni saqlaymiz; xato variant 🔴, to'g'ri ✅.
        try:
            await callback.message.edit_reply_markup(
                reply_markup=_answered_keyboard(question, question["correct_index"], option_index)
            )
        except Exception:
            pass

        if is_correct:
            # "Yaltiroq zarlar otiladi"
            try:
                await callback.message.answer_dice(emoji="🎲")
            except Exception:
                await callback.message.answer("✨🎲✨")

    await state.update_data(score=score, answered_current=True, waiting=False)

    if not callback.message:
        return

    if per_question > 0:
        # Berilgan vaqt tugasa _timeout_advance avtomatik keyingisini boshlaydi.
        return

    # Vaqtsiz (∞) rejimda javobdan keyin keyingi savolga o'tamiz.
    key = _timer_key(callback.message.chat.id, callback.from_user.id)
    _cancel_timer(key)
    await _advance_to_next(
        callback.message, lang, state, key, current_index, total, user=callback.from_user
    )


def _results_text(lang: str, chat_id: int) -> str:
    ranked = db.get_group_scores(chat_id)
    if not ranked:
        return t(lang, "group_no_results")
    lines = [t(lang, "group_results"), ""]
    for index, row in enumerate(ranked, start=1):
        name = html.escape(str(row.get("name") or "unknown"))
        score = int(row.get("score", 0))
        answered = int(row.get("answered", 0))
        lines.append(f"{index}. {name} — <b>{score}</b>/{answered}")
    return "\n".join(lines)


@router.message(Command("sendquiz"), Quiz.play)
async def cmd_sendquiz(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        await message.answer(t(lang, "sendquiz_usage"))
        return
    target = parts[1].strip()
    data = await state.get_data()
    questions = data.get("questions") or []
    per_question = int(data.get("per_question") or 0)
    if not questions:
        await message.answer(t(lang, "quiz_ask"))
        return

    try:
        # Ulashish fayli
        payload = json.dumps({"questions": questions}, ensure_ascii=False, indent=2).encode("utf-8")
        await message.bot.send_document(
            chat_id=target,
            document=BufferedInputFile(payload, filename="quiz.json"),
            caption=t(lang, "quiz_share"),
        )
        # Telegram quiz-polli yuborish
        await _send_polls_to_chat(message.bot, target, lang, questions, per_question)
        await message.answer(t(lang, "sendquiz_sent", target=html.escape(target)))
    except Exception as exc:
        log.exception("sendquiz failed")
        await message.answer(t(lang, "sendquiz_error") + f"\n<code>{html.escape(str(exc))}</code>")


@router.message(Command("quizbot"))
async def cmd_quizbot(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "quizbot_link"), reply_markup=main_keyboard(lang))


@router.message(Command("results"))
async def cmd_results(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await message.answer(_results_text(lang, message.chat.id), reply_markup=main_keyboard(lang))


@router.message(Command("resetresults"))
async def cmd_reset_results(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    group_scores.pop(message.chat.id, None)
    db.clear_group_scores(message.chat.id)
    await message.answer(t(lang, "group_reset"), reply_markup=main_keyboard(lang))


@router.poll_answer()
async def quiz_poll_answer(event: PollAnswer) -> None:
    meta = poll_meta.get(event.poll_id) or db.get_poll_meta(event.poll_id)
    if not meta:
        return
    user = event.user
    if user is None:
        return
    chat_id = int(meta.get("chat_id") or 0)
    correct_index = int(meta.get("correct_index") or 0)
    selected = list(event.option_ids or [])
    is_correct = selected == [correct_index]
    _record_group_answer(chat_id, user, is_correct)


def _parse_seconds(text: str) -> int:
    digits = "".join(ch for ch in text if ch.isdigit())
    return int(digits) if digits else -1


async def _run_quiz_from_state(
    message: Message, lang: str, per_question: int, state: FSMContext
) -> None:
    data = await state.get_data()
    material = data.get("material") or ""
    questions = data.get("questions")
    await generate_quiz_flow(
        message,
        lang,
        material,
        per_question,
        state,
        questions=questions if isinstance(questions, list) else None,
    )


@router.message(Quiz.time, F.text)
async def quiz_time_text(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    per_question = _parse_seconds(message.text)
    if not 0 <= per_question <= 600:
        await message.answer(t(lang, "quiz_time"), reply_markup=quiz_time_keyboard())
        return
    await _run_quiz_from_state(message, lang, per_question, state)


@router.callback_query(F.data.startswith("quiztime:"), Quiz.time)
async def quiz_time_cb(callback: CallbackQuery, state: FSMContext) -> None:
    lang = get_lang(callback.from_user.id)
    try:
        per_question = int(callback.data.split(":", 1)[1])
    except ValueError:
        await callback.answer()
        return
    await callback.answer()
    if callback.message:
        await _run_quiz_from_state(callback.message, lang, per_question, state)


@router.callback_query(F.data.startswith("quiztime:"))
async def quiz_time_cb_fallback(callback: CallbackQuery, state: FSMContext) -> None:
    """FSM state yo'qolgan holatda ham vaqt tugmasini ishlatish."""
    lang = get_lang(callback.from_user.id)
    try:
        per_question = int(callback.data.split(":", 1)[1])
    except (ValueError, AttributeError):
        await callback.answer()
        return
    await callback.answer()
    if callback.message:
        await _run_quiz_from_state(callback.message, lang, per_question, state)


@router.message(Quiz.time)
async def quiz_time_invalid(message: Message) -> None:
    await message.answer(
        t(get_lang(message.from_user.id), "quiz_time"),
        reply_markup=quiz_time_keyboard(),
    )


# ---------------------------------------------------------------------------
# Tarjima
# ---------------------------------------------------------------------------

@router.message(Translate.text, F.text)
async def translate_text(message: Message, state: FSMContext) -> None:
    lang = get_lang(message.from_user.id)
    text = message.text.strip()
    if not text:
        await message.answer(t(lang, "no_text"))
        return
    await state.update_data(text=text)
    await state.set_state(Translate.lang)
    await message.answer(t(lang, "translate_target"), reply_markup=translate_keyboard())


@router.message(Translate.text)
async def translate_text_invalid(message: Message) -> None:
    await message.answer(t(get_lang(message.from_user.id), "no_text"))


@router.callback_query(F.data.startswith("tr:"), Translate.lang)
async def cb_translate(callback: CallbackQuery, state: FSMContext) -> None:
    target = callback.data.split(":", 1)[1]
    if target not in LANGS:
        await callback.answer()
        return
    lang = get_lang(callback.from_user.id)
    data = await state.get_data()
    source_text = data.get("text")
    await state.clear()
    await callback.answer()
    if not source_text:
        return
    if not await check_ai_ready(callback.message, lang) or not await check_rate(
        callback.message, lang
    ):
        return

    await safe_edit(callback.message, t(lang, "translating"))
    typing_task = asyncio.create_task(
        keep_typing(callback.message.bot, callback.message.chat.id, ChatAction.TYPING)
    )
    try:
        result = await ai.translate(source_text, target)
        await send_long(callback.message, result)
    except ai.AIError as exc:
        await callback.message.answer(
            ai_error_text(lang, exc)
        )
    except Exception:
        log.exception("Translation crashed")
        await callback.message.answer(t(lang, "error"))
    finally:
        typing_task.cancel()


# ---------------------------------------------------------------------------
# Erkin suhbat va fayllar
# ---------------------------------------------------------------------------

async def chat_flow(
    message: Message,
    lang: str,
    text: str,
    image: tuple[str, str] | None = None,
    stored_text: str | None = None,
) -> None:
    if not await check_ai_ready(message, lang) or not await check_rate(message, lang):
        return

    typing_task = asyncio.create_task(
        keep_typing(message.bot, message.chat.id, ChatAction.TYPING)
    )
    try:
        history = db.get_history(message.from_user.id, config.MAX_HISTORY)
        reply = await ai.chat(lang, history, text, image=image)
        db.add_message(message.from_user.id, "user", stored_text or text)
        db.add_message(message.from_user.id, "assistant", reply)
        await send_long(message, reply)
    except ai.AIError as exc:
        log.warning("Chat failed: %s", exc)
        await message.answer(ai_error_text(lang, exc))
    except Exception:
        log.exception("Chat crashed")
        await message.answer(t(lang, "error"))
    finally:
        typing_task.cancel()


@router.message(F.text, StateFilter(None), ~F.text.startswith("/"))
async def chat_text(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await chat_flow(message, lang, message.text)


@router.message(F.photo, StateFilter(None))
async def chat_photo(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    if not await check_ai_ready(message, lang):
        return

    buffer = io.BytesIO()
    try:
        await message.bot.download(message.photo[-1], destination=buffer)
    except Exception:
        log.exception("Photo download failed")
        await message.answer(t(lang, "error"))
        return

    caption = (message.caption or "").strip() or t(lang, "photo_default")
    payload = ai.image_payload(buffer.getvalue(), "image/jpeg")
    await chat_flow(
        message,
        lang,
        caption,
        image=payload,
        stored_text=f"[rasm] {caption}",
    )


@router.message(F.document, StateFilter(None))
async def chat_document(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    document = message.document
    name = document.file_name or "file"

    if document.file_size and document.file_size > 20 * 1024 * 1024:
        await message.answer(t(lang, "file_too_big"))
        return

    buffer = io.BytesIO()
    try:
        await message.bot.download(document, destination=buffer)
    except Exception:
        log.exception("Document download failed")
        await message.answer(t(lang, "error"))
        return

    try:
        text = files.extract_text(name, buffer.getvalue())
    except ValueError:
        await message.answer(t(lang, "unsupported_file"))
        return
    except Exception:
        log.exception("Document parsing failed")
        await message.answer(t(lang, "file_empty"))
        return

    if not text.strip():
        await message.answer(t(lang, "file_empty"))
        return

    caption = (message.caption or "").strip()
    prompt = (
        f"Student sent a file named '{name}'. Analyze it and help with the task.\n\n"
        f"File content:\n---\n{text}\n---"
    )
    if caption:
        prompt += f"\n\nStudent's request: {caption}"

    await chat_flow(
        message,
        lang,
        prompt,
        stored_text=f"[fayl: {name}] {caption}".strip(),
    )


@router.message(F.text.startswith("/"))
async def unknown_command(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "help"), reply_markup=main_keyboard(lang))


@router.message()
async def fallback(message: Message) -> None:
    lang = get_lang(message.from_user.id)
    await message.answer(t(lang, "help"), reply_markup=main_keyboard(lang))


@router.errors()
async def on_error(event) -> bool:
    log.error("Update processing failed", exc_info=getattr(event, "exception", None))
    return True


# ---------------------------------------------------------------------------
# Ishga tushirish
# ---------------------------------------------------------------------------

async def main() -> None:
    if not config.BOT_TOKEN:
        raise SystemExit(
            "BOT_TOKEN topilmadi. .env fayliga BOT_TOKEN=... qo'shing."
        )

    restart_delay = max(1.0, float(config.RESTART_DELAY or 5.0))
    health_runner = await keepalive.start_health_server()
    keepalive_task = keepalive.start_keepalive()
    while True:
        bot: Bot | None = None
        try:
            db.init_db()
            bot = Bot(
                token=config.BOT_TOKEN,
                default=DefaultBotProperties(
                    parse_mode=ParseMode.HTML,
                    link_preview_is_disabled=True,
                ),
            )

            # Bot umuman to'xtab qolmasin: get_me ham qayta urinadi.
            me = None
            for attempt in range(30):
                try:
                    me = await bot.get_me()
                    break
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    log.warning("get_me failed (%s/30): %s", attempt + 1, exc)
                    await asyncio.sleep(restart_delay)
            if me is None:
                raise RuntimeError("Bot get_me after retries failed")

            log.info("Bot ishga tushdi: @%s (id=%s)", me.username, me.id)
            if not config.ANTHROPIC_API_KEY:
                log.warning("ANTHROPIC_API_KEY bo'sh — AI funksiyalari ishlamaydi!")

            # Restart bo'lganda kelib qolgan update'larni ham o'qiymiz.
            await bot.delete_webhook(drop_pending_updates=False)

            # Polling ichkarisi va bizning supervisor ikkalasi ham qayta urinadi.
            await router.start_polling(
                bot,
                allowed_updates=router.resolve_used_update_types(),
                handle_as_tasks=True,
            )
        except asyncio.CancelledError:
            raise
        except KeyboardInterrupt:
            break
        except Exception as exc:
            log.exception("Polling crashed; restarting in %.1fs: %s", restart_delay, exc)
        finally:
            # Qayta start qilishdan oldin timerlar va sessionni tozalaymiz.
            for key in list(quiz_timers):
                _cancel_timer(key)
            if bot is not None:
                try:
                    await bot.session.close()
                except Exception:
                    log.debug("bot.session.close failed", exc_info=True)
            # storage close shutdown'da; restart'da SQLite fayl saqlanib qoladi.

        await asyncio.sleep(restart_delay)

    if keepalive_task is not None:
        keepalive_task.cancel()
    await keepalive.stop_health_server(health_runner)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
