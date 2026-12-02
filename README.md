# TalabaAI — @Talaba_ai_1000_bot

Talabalar uchun AI yordamchi Telegram bot (ko'rinadigan nomi: **Talabaai_bot**). Claude (Anthropic) modeli asosida ishlaydi.

## Nimalar qila oladi

| Funksiya | Natija |
|---|---|
| 💬 Savol-javob | Istalgan mavzuni tushuntirish, masala va topshiriqlarni bosqichma-bosqich yechish |
| 📄 Mustaqil ish | Titul varag'i, mundarija, kirish, bo'limlar, xulosa va adabiyotlar bilan **DOCX** |
| 📝 Referat | Xuddi shunday formatda qisqaroq **DOCX** |
| 🎓 Diplom ishi | Kirish (dolzarblik, maqsad, vazifalar), boblar, xulosa va manbalar bilan **DOCX** |
| 📊 Taqdimot | 6 ta professional shablonli **PPTX** (8/10/12/15 slayd) — AI har bir slayd tartibini o'zi tanlaydi |
| 🌐 Tarjima | O'zbek, rus va ingliz tillari o'rtasida |
| 📎 Fayllar | PDF, DOCX, TXT va rasmlarni tahlil qilish |
| 👤 Profil | Ism, guruh, universitet, o'qituvchi — titul varag'i uchun |

Bot uch tilda ishlaydi: **o'zbek, rus, ingliz**.

## 1. Anthropic API kaliti

Botga Claude modeli uchun kalit kerak (bepul emas, lekin arzon tariflar bor):

1. https://console.anthropic.com/settings/keys sahifasiga kiring
2. **Create Key** → kalitni nusxalang (`sk-ant-...`)
3. `.env` faylini oching va quyidagi qatorni to'ldiring:

```env
ANTHROPIC_API_KEY=sk-ant-...
```

> `.env` faylida Telegram bot tokeni allaqachon yozilgan.

## 2. Ishga tushirish

Eng oson yo'l — **`start.bat`** faylini ikki marta bosish.

Birinchi marta ishga tushganda u:
1. `.venv` virtual muhitini yaratadi
2. Kerakli kutubxonalarni o'rnatadi
3. Botni ishga tushiradi

Keyingi safar faqat botni ishga tushiradi.

### Qo'lda ishga tushirish (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python bot.py
```

To'xtatish uchun terminalda `Ctrl+C` bosing.

## 3. Telegram'da sozlash

1. Telegram'da **@Talaba_ai_1000_bot** ni oching va **Start** bosing.
2. Tilni tanlang.
3. **👤 Profilim** bo'limini to'ldiring — shunda hujjatlarga titul varag'i avtomatik qo'shiladi.
4. **📄 Mustaqil ish**, **🎓 Diplom ishi**, **📊 Slayd tayyorlash** yoki boshqa bo'limni tanlang va mavzuni yozing.
   Slaydlarda avval 6 ta shablondan birini tanlaysiz. AI esa mazmunga qarab har bir slayd tartibini o'zi tanlaydi: reja, ikki ustun, raqamlar, jarayon, iqtibos, bo'lim va xulosa — xuddi Gamma/Canva kabi.

Bot buyruqlari: `/start`, `/reset`, `/lang`, `/profile`, `/cancel`, `/help`.

Ixtiyoriy: @BotFather → `/setcommands` orqali buyruqlar ro'yxatini chiroyli qilish mumkin:

```text
start - Boshidan boshlash
reset - Suhbat tarixini tozalash
lang - Tilni o'zgartirish
profile - Profilni tahrirlash
help - Yordam
```

## Loyiha tuzilishi

```text
bot.py          — Telegram qismi: menyu, holatlar, handlerlar
ai.py           — Claude bilan ishlash: chat, hujjat, slayd, tarjima
docgen.py       — DOCX fayllarini yaratish (eski PPTX generatori ham shu yerda)
slidegen.py     — Gamma/Canva uslubidagi PPTX: 6 shablon va 9 xil avtomatik tartib
previews.py     — shablonlarning vizual tanlov rasmi (titul + kontent ko'rinishi)
files.py        — PDF/DOCX/TXT dan matn o'qish
db.py           — SQLite: foydalanuvchilar, profil, suhbat tarixi
i18n.py         — o'zbek/rus/ingliz matnlari
config.py       — .env sozlamalari
```

## Sozlamalar (`.env`)

| Kalit | Ma'nosi | Standart |
|---|---|---|
| `BOT_TOKEN` | Telegram bot tokeni | — |
| `ANTHROPIC_API_KEY` | Claude API kaliti | — |
| `ANTHROPIC_MODEL` | Model nomi | `claude-sonnet-4-5` |
| `MAX_HISTORY` | Suhbat xotirasidagi xabarlar soni | `16` |
| `RATE_LIMIT_PER_HOUR` | Bir foydalanuvchiga soatiga so'rov | `40` |
| `DB_PATH` | SQLite fayli | `talabaai.db` |

## Muhim eslatmalar

- **Xavfsizlik:** bot tokeni ochiq chatda yuborilgan. @BotFather → `/mybots` → bot → **API Token** → **Revoke** qilib, yangi tokenni `.env` ga yozishni tavsiya qilaman. Eski token bilan botni boshqalar ham boshqarishi mumkin.
- **Akademik halollik:** bot kuchli qoralama va tushuntirish beradi, lekin tayyor ishni tekshiruvsiz topshirish tavsiya etilmaydi. Matnni o'qib chiqing, o'z fikringizni qo'shing va o'qituvchi talablariga moslang.
- **Cheklovlar:** Telegram orqali yuklanadigan fayl 20 MB gacha; bitta hujjat 30–90 soniyada tayyorlanadi.
- **AI xatosi:** agar `AI kaliti sozlanmagan` chiqsa, `.env` dagi `ANTHROPIC_API_KEY` bo'sh yoki noto'g'ri.
- **Baza:** barcha foydalanuvchilar va suhbat tarixi `talabaai.db` faylida saqlanadi. O'chirsangiz, hammasi tozalanadi.

## Tez-tez uchraydigan muammolar

**`python` topilmadi**
Python 3.11+ o'rnating:

```powershell
winget install -e --id Python.Python.3.12
```

So'ng terminalni qayta oching.

**Bot javob bermayapti**
Terminalda xatolik bor-yo'qligini tekshiring. Token va API kaliti to'g'riligiga ishonch hosil qiling.

**`401 authentication_error`**
`ANTHROPIC_API_KEY` noto'g'ri yoki muddati tugagan. Yangi kalit oling. Claude Pro/Max obunasi API kalit bermaydi — kalit alohida, `console.anthropic.com` orqali olinadi.

**`ImportError: DLL load failed while importing etree`**
Visual C++ Redistributable yetishmayapti:

```powershell
winget install -e --id Microsoft.VCRedist.2015+.x64
```

So'ng terminalni qayta oching. `requirements.txt` da `lxml<6` qilib qo'yilgan — bu versiya Windowsda barqaror ishlaydi.

**Hujjat ochilmayapti**
DOCX uchun Word/LibreOffice, PPTX uchun PowerPoint/Google Slides kerak.
