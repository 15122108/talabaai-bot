"""Bot tavsifi, qisqa tavsifi va buyruqlar menyusini Telegramga o'rnatadi.

Ishlatish:  .venv\\Scripts\\python.exe setup_bot.py
"""
import json
import sys
import urllib.error
import urllib.request

import config

API = f"https://api.telegram.org/bot{config.BOT_TOKEN}"

SHORT_DESCRIPTIONS = {
    "uz": "Talabalar uchun AI yordamchi: hujjatlar, slaydlar, savol-javob va tarjima. 3 tilda ishlaydi.",
    "ru": "AI-помощник для студентов: документы, презентации, ответы на вопросы и перевод. 3 языка.",
    "en": "AI assistant for students: documents, slides, Q&A and translation. Works in 3 languages.",
}

DESCRIPTIONS = {
    "uz": (
        "👋 Salom! Men TalabaAI — talabalar uchun aqlli yordamchiman.\n\n"
        "📄 Mustaqil ish, referat va diplom ishi uchun tayyor DOCX hujjat\n"
        "📊 Zamonaviy PPTX taqdimotlar\n"
        "💬 Savollar va masalalarni bosqichma-bosqich yechish\n"
        "🌐 O'zbek, rus va ingliz tillariga tarjima\n"
        "📎 PDF, DOCX va rasmlarni tahlil qilish\n\n"
        "👇 Boshlash uchun Start tugmasini bosing va tilni tanlang."
    ),
    "ru": (
        "👋 Привет! Я TalabaAI — умный помощник для студентов.\n\n"
        "📄 Готовые DOCX: самостоятельная работа, реферат, диплом\n"
        "📊 Современные презентации PPTX\n"
        "💬 Объяснение тем и пошаговое решение задач\n"
        "🌐 Перевод на узбекский, русский и английский\n"
        "📎 Разбор PDF, DOCX и изображений\n\n"
        "👇 Нажмите Start и выберите язык."
    ),
    "en": (
        "👋 Hi! I am TalabaAI — a smart assistant for students.\n\n"
        "📄 Ready-made DOCX: coursework, essays and theses\n"
        "📊 Modern PPTX presentations\n"
        "💬 Topic explanations and step-by-step solutions\n"
        "🌐 Translation into Uzbek, Russian and English\n"
        "📎 Analysis of PDF, DOCX and images\n\n"
        "👇 Press Start and choose your language."
    ),
}

COMMANDS = {
    "uz": [
        ("start", "Boshidan boshlash"),
        ("menu", "Menyuni ko'rsatish"),
        ("help", "Yordam"),
        ("quiz", "Quiz bot — testni avtomatik qilish"),
        ("lang", "Tilni o'zgartirish"),
        ("profile", "Profilni to'ldirish"),
        ("reset", "Suhbatni tozalash"),
        ("cancel", "Bekor qilish"),
    ],
    "ru": [
        ("start", "Начать заново"),
        ("menu", "Показать меню"),
        ("help", "Помощь"),
        ("quiz", "Квиз-бот — автотест"),
        ("lang", "Сменить язык"),
        ("profile", "Заполнить профиль"),
        ("reset", "Очистить историю"),
        ("cancel", "Отменить"),
    ],
    "en": [
        ("start", "Start over"),
        ("menu", "Show menu"),
        ("help", "Help"),
        ("quiz", "Quiz bot — auto test"),
        ("lang", "Change language"),
        ("profile", "Fill in profile"),
        ("reset", "Clear history"),
        ("cancel", "Cancel"),
    ],
}


def call(method: str, payload: dict) -> dict:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        f"{API}/{method}",
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"{method} xatosi: HTTP {exc.code} — {detail}") from exc

    if not data.get("ok"):
        raise SystemExit(f"{method} xatosi: {data}")
    return data


def main() -> None:
    if not config.BOT_TOKEN:
        raise SystemExit("BOT_TOKEN topilmadi. .env faylini tekshiring.")

    # Standart (til aniqlanmasa) — o'zbekcha
    call("setMyDescription", {"description": DESCRIPTIONS["uz"]})
    call("setMyShortDescription", {"short_description": SHORT_DESCRIPTIONS["uz"]})
    call(
        "setMyCommands",
        {"commands": [{"command": c, "description": d} for c, d in COMMANDS["uz"]]},
    )

    for code in ("uz", "ru", "en"):
        call(
            "setMyDescription",
            {"description": DESCRIPTIONS[code], "language_code": code},
        )
        call(
            "setMyShortDescription",
            {"short_description": SHORT_DESCRIPTIONS[code], "language_code": code},
        )
        call(
            "setMyCommands",
            {
                "commands": [{"command": c, "description": d} for c, d in COMMANDS[code]],
                "language_code": code,
            },
        )
        print(f"{code}: tavsif va buyruqlar o'rnatildi")

    print("Tayyor! Bot profilini Telegramda qayta ochib ko'ring.")


if __name__ == "__main__":
    sys.exit(main())
