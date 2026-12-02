"""Interfeys matnlari: o'zbek, rus va ingliz tillari."""

LANGS = ("uz", "ru", "en")

LANG_LABELS = {
    "uz": "🇺🇿 O'zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
}

AI_LANGUAGE = {
    "uz": "Uzbek (Latin script)",
    "ru": "Russian",
    "en": "English",
}

TEXTS = {
    "uz": {
        "choose_lang": (
            "👋 Assalomu alaykum! / Здравствуйте! / Hello!\n\n"
            "🌐 Tilni tanlang / Выберите язык / Choose language:"
        ),
        "lang_set": "✅ Til o'zbekchaga o'zgartirildi.",
        "welcome": (
            "Assalomu alaykum, <b>{name}</b>! 👋\n\n"
            "Men <b>TalabaAI</b> — talabalar uchun aqlli yordamchiman. "
            "Sizga nimalarda yordam beraman:\n\n"
            "📄 <b>Hujjatlar</b> — mustaqil ish, referat va diplom ishi uchun titul varag'i, "
            "mundarija va adabiyotlar bilan DOCX\n"
            "📊 <b>Taqdimotlar</b> — zamonaviy dizayndagi PPTX slaydlar\n"
            "💬 <b>Savol-javob</b> — mavzularni tushuntirish va masalalarni bosqichma-bosqich yechish\n"
            "🌐 <b>Tarjima</b> — o'zbek, rus va ingliz tillari\n"
            "📎 <b>Fayllar</b> — PDF, DOCX va rasmlarni tahlil qilish\n\n"
            "Boshlash uchun pastdagi menyudan tanlang yoki savolingizni yozing 👇\n\n"
            "<i>Maslahat: avval 👤 Profilim bo'limini to'ldiring — hujjatlarga ismingiz "
            "avtomatik qo'shiladi.</i>"
        ),
        "welcome_back": "🏠 Asosiy menyu. Nima qilamiz?",
        "btn_chat": "💬 AI bilan suhbat",
        "btn_mustaqil": "📄 Mustaqil ish",
        "btn_diplom": "🎓 Diplom ishi",
        "btn_slides": "📊 Slayd tayyorlash",
        "btn_referat": "📝 Referat",
        "btn_translate": "🌐 Tarjima",
        "btn_lang": "🌐 Til",
        "btn_profile": "👤 Profilim",
        "btn_help": "❓ Yordam",
        "btn_quiz": "🧪 Quiz bot",
        "help_ask": (
            "🤖 <b>AI yordam rejimi</b>\n\n"
            "Botdan qanday foydalanish, kerakli bo'lim, mustaqil ish, slayd yoki boshqa "
            "savolingizni yozing — AI o'zi yordam beradi. Chiqish uchun boshqa menyu "
            "tugmasini bosing."
        ),
        "quiz_ask": (
            "🧪 <b>Quiz bot</b>\n\n"
            "Yakuniy testni yuboring — <b>PDF</b>, DOCX, TXT, matn yoki rasm. "
            "Testni ichida qancha savol bo'lsa ham (100, 300, 1000...) <b>hammasini</b> tuzadi; "
            "limit yo'q, ortiqcha ham kam ham emas. Savollar tartibi saqlanadi; "
            "javob va savol joylari aralash bo'lsa ham to'g'ri javobni ajratadi; "
            "✓/✔/☑ belgili to'g'ri javobni to'g'ri sifatida oladi. "
            "PDF sifatida tashlangan test avtomatik quiz bo'ladi."
        ),
        "quiz_time": "⏱️ Har bir savol uchun vaqt (soniya)? Test soni cheksiz; vaqtni ∞ qoldiring yoki sonni yozing.",
        "quiz_ready": "✅ {count} ta test savoli tayyor. Javoblang!",
        "quiz_generating": "🧪 Test tuzilmoqda...",
        "quiz_too_short": "Material juda qisqa. Kamida 5 ta belgi yuboring.",
        "quiz_start": (
            "▶️ <b>Testni boshlang.</b>\n\n"
            "To'g'ri javob test tugagunicha ko'rinmaydi; siz javobni tanlagach to'g'ri javob + izoh chiqadi. "
            "Savollar hujjatdagi tartibda. Oxirida <b>score</b> (nechta to'g'ri) ko'rsatiladi."
        ),
        "quiz_start_btn": "▶️ Testni boshlash",
        "quiz_timeout": "⏱️ Vaqt tugadi. Javob belgilanmadi.",
        "quiz_next": "➡️ Keyingi savol...",
        "quiz_poll_btn": "📨 Telegram quiz-polli",
        "quiz_correct": "To'g'ri!",
        "quiz_wrong": "Noto'g'ri.",
        "quiz_correct_answer": "To'g'ri javob:",
        "quiz_score": "✅ <b>Test tugadi!</b>\n\nSizning natijangiz: <b>{score}/{total}</b>",
        "quiz_already": "Bu savolga allaqachon javob berdingiz.",
        "quizbot_link": (
            "🔗 Telegram Quiz Bot: https://t.me/QuizBot\n\n"
            "@QuizBot — <i>Create a quiz with several multiple choice questions and test your friends.</i>\n"
            "Uning public Bot API kontrol API'si yo'q; shuning uchun bu bot uni ichida avtomatik boshqara olmaydi. "
            "Shu botning o'zi native Telegram quiz-polli + bitta-bitta test rejimi qiladi; /quiz va /sendquiz."
        ),
        "sendquiz_usage": "📤 Guruhga kanalga test yuborish: <code>/sendquiz @guruh</code> yoki <code>/sendquiz -100123456789</code>. Bot guruhda/kanalda admin bo'lishi kerak.",
        "sendquiz_sent": "📤 Test {target} ga yuborildi. Guruhda javoblarni ko'rish: /results",
        "sendquiz_error": "⚠️ Yuborilmadi. Bot guruhda/kanalda adminligini va username/chat_id ni tekshiring.",
        "group_results": "🏆 <b>Guruh natijalari</b>\nKim qancha to'g'ri javob berdi:",
        "group_no_results": "Hali natijalar yo'q.",
        "group_reset": "🧹 Guruh natijalari tozalandi.",
        "quiz_share": "📎 Ulashish uchun tayyor <b>quiz.json</b>. Ulashingiz mumkin.",
        "quiz_edit_hint": (
            "✏️ Tahrirlash uchun quiz.json dagi savol/variantlarni o'zgartirib qayta yuboring. "
            "quiz.md ni ko'rish uchun. O'zgargan json avtomatik quiz bo'ladi."
        ),
        "chat_mode": (
            "💬 <b>Suhbat rejimi</b>\n\n"
            "Savolingizni, masalangizni yoki topshiriq matnini yozing. "
            "Rasm ham yuborishingiz mumkin — tahlil qilib beraman.\n\n"
            "Tarixni tozalash uchun /reset buyrug'ini yuboring."
        ),
        "ask_mustaqil": (
            "📄 <b>Mustaqil ish</b>\n\n"
            "Mavzuni yozing. Xohlasangiz, talablarni ham qo'shing: fan nomi, "
            "sahifalar soni, bo'limlar soni, tuzilishi.\n\n"
            "Masalan: <i>«Marketing asoslari. 10 sahifa, 3 bo'lim, 6 ta manba»</i>"
        ),
        "ask_diplom": (
            "🎓 <b>Diplom ishi</b>\n\n"
            "Diplom mavzusini yozing. Qo'shimcha talablarni ham qo'shishingiz mumkin: "
            "yo'nalish, bo'limlar soni, hajm.\n\n"
            "Masalan: <i>«Kichik biznesni rivojlantirish yo'llari. 5 bob, 25 sahifa»</i>"
        ),
        "ask_referat": (
            "📝 <b>Referat</b>\n\n"
            "Mavzuni yozing. Qo'shimcha talablarni ham qo'shishingiz mumkin.\n\n"
            "Masalan: <i>«Axborot texnologiyalari ta'limda. 7 sahifa»</i>"
        ),
        "ask_slides": (
            "📊 <b>Taqdimot (PPTX)</b>\n\n"
            "Taqdimot mavzusini yozing.\n\n"
            "Masalan: <i>«Sun'iy intellekt va uning kelajagi»</i>"
        ),
        "ask_slide_count": "Nechta slayd tayyorlaymiz?",
        "slides_choose_theme": (
            "🎨 <b>Taqdimot shabloni</b>\n\n"
            "6 ta professional shablondan birini tanlang. AI har bir slayd uchun mos "
            "tartibni o'zi tanlaydi — xuddi Gamma va Canva kabi: reja, ikki ustun, "
            "raqamlar, jarayon, iqtibos va boshqalar.\n\n"
            "<i>Pastdagi tugmadan shablonni tanlang 👇</i>"
        ),
        "theme_selected": (
            "✅ Shablon tanlandi: <b>{theme}</b>\n\n"
            "Endi taqdimot mavzusini yozing — tuzilishni AI avtomatik tanlaydi.\n\n"
            "Masalan: <i>«Sun'iy intellekt va uning kelajagi»</i>"
        ),
        "theme_pick_hint": "🎨 Iltimos, avval shablonni pastdagi tugmalardan birini bosib tanlang.",
        "theme_label": "🎨 Shablon: {theme}",
        "theme_navy": "🎓 Akademik",
        "theme_light": "⬜ Minimal",
        "theme_emerald": "🌿 Tabiat",
        "theme_violet": "🎨 Ijodiy",
        "theme_crimson": "🔥 Kuchli",
        "theme_graphite": "⚫ Grafit",
        "translate_ask": "🌐 <b>Tarjima</b>\n\nTarjima qilish uchun matnni yuboring:",
        "translate_target": "Qaysi tilga tarjima qilamiz?",
        "translating": "🌐 Tarjima qilinmoqda...",
        "thinking": "⏳ Tayyorlanmoqda... Bu 30–90 soniya vaqt olishi mumkin.",
        "doc_ready": "📄 Hujjatingiz tayyor!",
        "slides_ready": "📊 Taqdimotingiz tayyor!",
        "slides_auto": "🤖 Slaydlar tuzilishi AI tomonidan avtomatik tanlandi.",
        "error": "⚠️ Xatolik yuz berdi. Iltimos, birozdan so'ng qaytadan urinib ko'ring.",
        "no_key": (
            "🔑 AI kaliti sozlanmagan.\n\n"
            "Administrator <code>.env</code> fayliga <code>ANTHROPIC_API_KEY</code> "
            "qiymatini qo'shishi kerak."
        ),
        "no_credits": (
            "💳 AI hisob balansi tugagan.\n\n"
            "Administrator <code>console.anthropic.com</code> → "
            "<b>Plans &amp; Billing</b> bo'limida hisobni to'ldirishi kerak. "
            "To'ldirilgach AI yana ishlaydi."
        ),
        "rate_limited": (
            "⏳ So'rovlar limiti tugadi (soatiga {limit} ta). "
            "Iltimos, bir oz kutib, keyin qayta urinib ko'ring."
        ),
        "reset_ok": "🧹 Suhbat tarixi tozalandi. Yangidan boshlaymiz!",
        "cancelled": "❌ Bekor qilindi.",
        "profile_missing": (
            "👤 <b>Profil</b>\n\n"
            "Hujjatlar titul varag'i uchun ma'lumotlaringizni kiritamiz. "
            "Bu atigi 4 ta savol."
        ),
        "ask_name": "1/4. Ism va familiyangizni yozing (masalan: <i>Aziz Karimov</i>):",
        "ask_group": "2/4. Guruhingizni yozing (masalan: <i>101-AT</i>):",
        "ask_uni": "3/4. Universitet va fakultetingizni yozing:",
        "ask_teacher": "4/4. O'qituvchingizning F.I.Sh.ni yozing:",
        "profile_saved": "✅ Profil saqlandi! Endi hujjatlarga titul varag'i qo'shiladi.",
        "profile_title": "👤 <b>Profilingiz</b>",
        "profile_edit": "✏️ Tahrirlash",
        "help": (
            "❓ <b>Yordam</b>\n\n"
            "<b>Buyruqlar:</b>\n"
            "/start — boshidan boshlash (til tanlash)\n"
            "/reset — suhbat tarixini tozalash\n"
            "/lang — tilni o'zgartirish\n"
            "/profile — profilni to'ldirish yoki tahrirlash\n"
            "/cancel — joriy amalni bekor qilish\n\n"
            "🌐 Tilni almashtirish uchun menyudagi «🌐 Til» tugmasini bosing.\n\n"
            "<b>Nimalar qila olaman:</b>\n"
            "• Savollarga javob berish va mavzularni tushuntirish\n"
            "• Mustaqil ish, referat va diplom ishi uchun DOCX hujjat\n"
            "• 6 xil shablonli, avtomatik joylashuvli PPTX taqdimot\n"
            "• PDF, DOCX, TXT va rasmlarni tahlil qilish\n"
            "• O'zbek, rus va ingliz tillariga tarjima\n\n"
            "<b>Maslahat:</b> mavzuni qanchalik aniq yozsangiz, natija shunchalik yaxshi bo'ladi."
        ),
        "unsupported_file": "❌ Bu fayl turi qo'llab-quvvatlanmaydi. PDF, DOCX, TXT yoki rasm yuboring.",
        "file_too_big": "❌ Fayl juda katta. 20 MB dan kichik fayl yuboring.",
        "file_empty": "❌ Fayldan matn o'qib bo'lmadi. Boshqa fayl yuborib ko'ring.",
        "file_reading": "📎 Fayl o'qilmoqda...",
        "no_text": "Iltimos, matn yuboring.",
        "profile_need_name": "Iltimos, ismingizni matn ko'rinishida yozing.",
        "photo_default": "Bu rasmda nima yozilganini tushuntirib bering va topshiriqni yechib bering.",
    },
    "ru": {
        "choose_lang": (
            "👋 Assalomu alaykum! / Здравствуйте! / Hello!\n\n"
            "🌐 Tilni tanlang / Выберите язык / Choose language:"
        ),
        "lang_set": "✅ Язык изменён на русский.",
        "welcome": (
            "Здравствуйте, <b>{name}</b>! 👋\n\n"
            "Я <b>TalabaAI</b> — умный помощник для студентов. Чем могу помочь:\n\n"
            "📄 <b>Документы</b> — самостоятельная работа, реферат и диплом в DOCX "
            "с титульным листом, содержанием и списком литературы\n"
            "📊 <b>Презентации</b> — современные слайды PPTX\n"
            "💬 <b>Вопросы и задачи</b> — объяснение тем и пошаговое решение\n"
            "🌐 <b>Перевод</b> — узбекский, русский и английский\n"
            "📎 <b>Файлы</b> — разбор PDF, DOCX и изображений\n\n"
            "Выберите раздел в меню ниже или просто напишите вопрос 👇\n\n"
            "<i>Совет: сначала заполните 👤 Профиль — данные автоматически попадут "
            "на титульный лист.</i>"
        ),
        "welcome_back": "🏠 Главное меню. Что делаем?",
        "btn_chat": "💬 Чат с AI",
        "btn_mustaqil": "📄 Самостоятельная работа",
        "btn_diplom": "🎓 Дипломная работа",
        "btn_slides": "📊 Презентация",
        "btn_referat": "📝 Реферат",
        "btn_translate": "🌐 Перевод",
        "btn_lang": "🌐 Язык",
        "btn_profile": "👤 Профиль",
        "btn_help": "❓ Помощь",
        "btn_quiz": "🧪 Квиз-бот",
        "help_ask": (
            "🤖 <b>Режим AI-помощи</b>\n\n"
            "Напишите, как пользоваться ботом, какой раздел нужен, про курсовую, "
            "презентации или другой вопрос — AI сам поможет. Чтобы выйти, нажмите "
            "другую кнопку меню."
        ),
        "quiz_ask": (
            "🧪 <b>Квиз-бот</b>\n\n"
            "Пришлите итоговый тест — <b>PDF</b>, DOCX, TXT, текст или картинку. "
            "Сколько бы вопросов ни было внутри (100, 300, 1000...), составит <b>все</b>; "
            "без лимита, лишних и пропусков нет. Порядок вопросов сохраняется; "
            "если места вопросов и ответов перемешаны, всё равно сопоставит; "
            "правильный ответ по ✓/✔/☑ будет отмечен правильно. "
            "Тест в PDF автоматически станет quiz."
        ),
        "quiz_time": "⏱️ Время на каждый вопрос (сек)? Число вопросов без лимита; оставьте ∞ или введите число.",
        "quiz_ready": "✅ Готово вопросов: {count}. Отвечайте!",
        "quiz_generating": "🧪 Составляю тест...",
        "quiz_too_short": "Материал слишком короткий. Пришлите не меньше 5 символов.",
        "quiz_start": (
            "▶️ <b>Начать тест.</b>\n\n"
            "Правильный ответ не виден до конца; после выбора показывается правильный ответ + пояснение. "
            "Вопросы идут в порядке документа. В конце показывается <b>score</b>."
        ),
        "quiz_start_btn": "▶️ Начать тест",
        "quiz_timeout": "⏱️ Время вышло. Ответ не выбран.",
        "quiz_next": "➡️ Следующий вопрос...",
        "quiz_poll_btn": "📨 Telegram quiz-poll",
        "quiz_correct": "Верно!",
        "quiz_wrong": "Неверно.",
        "quiz_correct_answer": "Правильный ответ:",
        "quiz_score": "✅ <b>Тест завершён!</b>\n\nВаш результат: <b>{score}/{total}</b>",
        "quiz_already": "На этот вопрос вы уже ответили.",
        "quizbot_link": (
            "🔗 Telegram Quiz Bot: https://t.me/QuizBot\n\n"
            "@QuizBot — <i>Create a quiz with several multiple choice questions and test your friends.</i>\n"
            "У него нет public Bot API контроля; этот бот не может управлять им изнутри. "
            "Сам бот уже делает native Telegram quiz-poll + режим по одному вопросу; /quiz и /sendquiz."
        ),
        "sendquiz_usage": "📤 Отправить тест в группу/канал: <code>/sendquiz @group</code> или <code>/sendquiz -100123456789</code>. Бот должен быть админом.",
        "sendquiz_sent": "📤 Тест отправлен в {target}. Результаты в группе: /results",
        "sendquiz_error": "⚠️ Не удалось отправить. Проверьте админ-права бота и username/chat_id.",
        "group_results": "🏆 <b>Результаты группы</b>\nКто сколько правильных ответил:",
        "group_no_results": "Результатов пока нет.",
        "group_reset": "🧹 Результаты группы очищены.",
        "quiz_share": "📎 Готовый <b>quiz.json</b>. Можно поделиться.",
        "quiz_edit_hint": (
            "✏️ Для редактирования измените вопросы/варианты в quiz.json и отправьте снова. "
            "quiz.md — для просмотра. Изменённый json станет quiz."
        ),
        "chat_mode": (
            "💬 <b>Режим чата</b>\n\n"
            "Напишите вопрос, задачу или текст задания. Можно отправить и фото — "
            "я разберу, что на нём написано.\n\n"
            "Чтобы очистить историю, отправьте /reset."
        ),
        "ask_mustaqil": (
            "📄 <b>Самостоятельная работа</b>\n\n"
            "Напишите тему. Можно добавить требования: предмет, количество страниц, "
            "разделов, структуру.\n\n"
            "Например: <i>«Основы маркетинга. 10 страниц, 3 раздела, 6 источников»</i>"
        ),
        "ask_diplom": (
            "🎓 <b>Дипломная работа</b>\n\n"
            "Напишите тему диплома. Можно добавить требования: направление, "
            "количество глав, объём.\n\n"
            "Например: <i>«Пути развития малого бизнеса. 5 глав, 25 страниц»</i>"
        ),
        "ask_referat": (
            "📝 <b>Реферат</b>\n\n"
            "Напишите тему. Можно добавить требования.\n\n"
            "Например: <i>«Информационные технологии в образовании. 7 страниц»</i>"
        ),
        "ask_slides": (
            "📊 <b>Презентация (PPTX)</b>\n\n"
            "Напишите тему презентации.\n\n"
            "Например: <i>«Искусственный интеллект и его будущее»</i>"
        ),
        "ask_slide_count": "Сколько слайдов подготовить?",
        "slides_choose_theme": (
            "🎨 <b>Шаблон презентации</b>\n\n"
            "Выберите один из 6 профессиональных шаблонов. AI сам подберёт подходящий "
            "макет для каждого слайда — как в Gamma и Canva: план, две колонки, "
            "цифры, процесс, цитата и другие.\n\n"
            "<i>Выберите шаблон кнопкой ниже 👇</i>"
        ),
        "theme_selected": (
            "✅ Шаблон выбран: <b>{theme}</b>\n\n"
            "Теперь напишите тему презентации — структуру AI подберёт автоматически.\n\n"
            "Например: <i>«Искусственный интеллект и его будущее»</i>"
        ),
        "theme_pick_hint": "🎨 Пожалуйста, сначала выберите шаблон кнопкой ниже.",
        "theme_label": "🎨 Шаблон: {theme}",
        "theme_navy": "🎓 Академический",
        "theme_light": "⬜ Минимал",
        "theme_emerald": "🌿 Природа",
        "theme_violet": "🎨 Творческий",
        "theme_crimson": "🔥 Сильный",
        "theme_graphite": "⚫ Графит",
        "translate_ask": "🌐 <b>Перевод</b>\n\nОтправьте текст для перевода:",
        "translate_target": "На какой язык перевести?",
        "translating": "🌐 Перевожу...",
        "thinking": "⏳ Готовлю... Это может занять 30–90 секунд.",
        "doc_ready": "📄 Ваш документ готов!",
        "slides_ready": "📊 Ваша презентация готова!",
        "slides_auto": "🤖 Структуру слайдов AI подобрал автоматически.",
        "error": "⚠️ Произошла ошибка. Попробуйте ещё раз чуть позже.",
        "no_key": (
            "🔑 Ключ AI не настроен.\n\n"
            "Администратору нужно добавить <code>ANTHROPIC_API_KEY</code> в файл "
            "<code>.env</code>."
        ),
        "no_credits": (
            "💳 Баланс AI-аккаунта исчерпан.\n\n"
            "Администратору нужно пополнить счёт на <code>console.anthropic.com</code> → "
            "<b>Plans &amp; Billing</b>. После пополнения AI снова заработает."
        ),
        "rate_limited": (
            "⏳ Лимит запросов исчерпан ({limit} в час). "
            "Подождите немного и попробуйте снова."
        ),
        "reset_ok": "🧹 История чата очищена. Начнём заново!",
        "cancelled": "❌ Отменено.",
        "profile_missing": (
            "👤 <b>Профиль</b>\n\n"
            "Заполним данные для титульного листа документов. Всего 4 вопроса."
        ),
        "ask_name": "1/4. Напишите имя и фамилию (например: <i>Азиз Каримов</i>):",
        "ask_group": "2/4. Напишите группу (например: <i>101-АТ</i>):",
        "ask_uni": "3/4. Напишите университет и факультет:",
        "ask_teacher": "4/4. Напишите Ф.И.О. преподавателя:",
        "profile_saved": "✅ Профиль сохранён! Теперь в документы будет добавляться титульный лист.",
        "profile_title": "👤 <b>Ваш профиль</b>",
        "profile_edit": "✏️ Изменить",
        "help": (
            "❓ <b>Помощь</b>\n\n"
            "<b>Команды:</b>\n"
            "/start — начать заново (выбор языка)\n"
            "/reset — очистить историю чата\n"
            "/lang — сменить язык\n"
            "/profile — заполнить или изменить профиль\n"
            "/cancel — отменить текущее действие\n\n"
            "🌐 Чтобы сменить язык, нажмите «🌐 Язык» в меню.\n\n"
            "<b>Что я умею:</b>\n"
            "• Отвечать на вопросы и объяснять темы\n"
            "• Делать DOCX для самостоятельной, реферата и диплома\n"
            "• Готовить PPTX-презентации в 6 шаблонах с автоматической вёрсткой\n"
            "• Разбирать PDF, DOCX, TXT и изображения\n"
            "• Переводить на узбекский, русский и английский\n\n"
            "<b>Совет:</b> чем точнее описана тема, тем лучше результат."
        ),
        "unsupported_file": "❌ Этот тип файла не поддерживается. Отправьте PDF, DOCX, TXT или изображение.",
        "file_too_big": "❌ Файл слишком большой. Отправьте файл меньше 20 МБ.",
        "file_empty": "❌ Не удалось прочитать текст из файла. Попробуйте другой файл.",
        "file_reading": "📎 Читаю файл...",
        "no_text": "Пожалуйста, отправьте текст.",
        "profile_need_name": "Пожалуйста, напишите имя текстом.",
        "photo_default": "Объясни, что написано на этом изображении, и реши задание.",
    },
    "en": {
        "choose_lang": (
            "👋 Assalomu alaykum! / Здравствуйте! / Hello!\n\n"
            "🌐 Tilni tanlang / Выберите язык / Choose language:"
        ),
        "lang_set": "✅ Language changed to English.",
        "welcome": (
            "Hello, <b>{name}</b>! 👋\n\n"
            "I am <b>TalabaAI</b> — a smart assistant for students. Here is what I can do:\n\n"
            "📄 <b>Documents</b> — coursework, essays and theses in DOCX with a title page, "
            "contents and references\n"
            "📊 <b>Presentations</b> — modern PPTX slide decks\n"
            "💬 <b>Questions & tasks</b> — topic explanations and step-by-step solutions\n"
            "🌐 <b>Translation</b> — Uzbek, Russian and English\n"
            "📎 <b>Files</b> — analysis of PDF, DOCX and images\n\n"
            "Pick a menu item below or just type your question 👇\n\n"
            "<i>Tip: fill in 👤 Profile first — your details will be added to title pages "
            "automatically.</i>"
        ),
        "welcome_back": "🏠 Main menu. What shall we do?",
        "btn_chat": "💬 Chat with AI",
        "btn_mustaqil": "📄 Coursework",
        "btn_diplom": "🎓 Thesis",
        "btn_slides": "📊 Presentation",
        "btn_referat": "📝 Essay",
        "btn_translate": "🌐 Translation",
        "btn_lang": "🌐 Language",
        "btn_profile": "👤 Profile",
        "btn_help": "❓ Help",
        "btn_quiz": "🧪 Quiz bot",
        "help_ask": (
            "🤖 <b>AI help mode</b>\n\n"
            "Ask how to use the bot, which section you need, about coursework, slides or "
            "anything else — the AI will help. To exit, press another menu button."
        ),
        "quiz_ask": (
            "🧪 <b>Quiz bot</b>\n\n"
            "Send the final test — <b>PDF</b>, DOCX, TXT, text or image. "
            "However many questions are inside (100, 300, 1000...), it builds <b>all</b>; "
            "no limit, no extra, no missing. Question order is preserved; "
            "if question and answer positions are shuffled, it still matches them; "
            "a correct answer marked ✓/✔/☑ is used as correct. "
            "A PDF test becomes a quiz automatically."
        ),
        "quiz_time": "⏱️ Time per question (seconds)? Question count has no limit; leave ∞ or type a number.",
        "quiz_ready": "✅ {count} questions ready. Answer!",
        "quiz_generating": "🧪 Building the test...",
        "quiz_too_short": "Material is too short. Send at least 5 characters.",
        "quiz_start": (
            "▶️ <b>Start the test.</b>\n\n"
            "The correct answer is hidden until you answer; after choosing you see correct answer + explanation. "
            "Questions are in document order. A final <b>score</b> is shown."
        ),
        "quiz_start_btn": "▶️ Start test",
        "quiz_timeout": "⏱️ Time is up. No answer selected.",
        "quiz_next": "➡️ Next question...",
        "quiz_poll_btn": "📨 Telegram quiz-poll",
        "quiz_correct": "Correct!",
        "quiz_wrong": "Wrong.",
        "quiz_correct_answer": "Correct answer:",
        "quiz_score": "✅ <b>Test finished!</b>\n\nYour score: <b>{score}/{total}</b>",
        "quiz_already": "You already answered this question.",
        "quizbot_link": (
            "🔗 Telegram Quiz Bot: https://t.me/QuizBot\n\n"
            "@QuizBot — <i>Create a quiz with several multiple choice questions and test your friends.</i>\n"
            "It has no public Bot API control; this bot cannot control it from inside. "
            "This bot already provides native Telegram quiz-polls + one-at-a-time test mode; /quiz and /sendquiz."
        ),
        "sendquiz_usage": "📤 Send test to a group/channel: <code>/sendquiz @group</code> or <code>/sendquiz -100123456789</code>. Bot must be admin.",
        "sendquiz_sent": "📤 Test sent to {target}. Group results: /results",
        "sendquiz_error": "⚠️ Could not send. Check bot admin rights and username/chat_id.",
        "group_results": "🏆 <b>Group results</b>\nWho answered correctly and how much:",
        "group_no_results": "No results yet.",
        "group_reset": "🧹 Group results cleared.",
        "quiz_share": "📎 Ready <b>quiz.json</b>. You can share it.",
        "quiz_edit_hint": (
            "✏️ To edit, change questions/options in quiz.json and send it back. "
            "quiz.md is for viewing. Edited json becomes a quiz."
        ),
        "chat_mode": (
            "💬 <b>Chat mode</b>\n\n"
            "Send me a question, a problem or an assignment. You can also send a photo "
            "and I will read it.\n\n"
            "To clear the history, send /reset."
        ),
        "ask_mustaqil": (
            "📄 <b>Coursework</b>\n\n"
            "Send the topic. You may add requirements: subject, page count, "
            "number of sections, structure.\n\n"
            "Example: <i>«Basics of marketing. 10 pages, 3 sections, 6 sources»</i>"
        ),
        "ask_diplom": (
            "🎓 <b>Thesis</b>\n\n"
            "Send the thesis topic. You may add requirements: field, number of "
            "chapters, volume.\n\n"
            "Example: <i>«Ways to develop small business. 5 chapters, 25 pages»</i>"
        ),
        "ask_referat": (
            "📝 <b>Essay</b>\n\n"
            "Send the topic. You may add requirements.\n\n"
            "Example: <i>«Information technologies in education. 7 pages»</i>"
        ),
        "ask_slides": (
            "📊 <b>Presentation (PPTX)</b>\n\n"
            "Send the presentation topic.\n\n"
            "Example: <i>«Artificial intelligence and its future»</i>"
        ),
        "ask_slide_count": "How many slides should I make?",
        "slides_choose_theme": (
            "🎨 <b>Presentation template</b>\n\n"
            "Pick one of the 6 professional templates. The AI automatically chooses the "
            "best layout for every slide — just like Gamma and Canva: agenda, two columns, "
            "numbers, timeline, quote and more.\n\n"
            "<i>Choose a template with the buttons below 👇</i>"
        ),
        "theme_selected": (
            "✅ Template selected: <b>{theme}</b>\n\n"
            "Now send the presentation topic — the AI will choose the structure automatically.\n\n"
            "Example: <i>«Artificial intelligence and its future»</i>"
        ),
        "theme_pick_hint": "🎨 Please pick a template with the buttons below first.",
        "theme_label": "🎨 Template: {theme}",
        "theme_navy": "🎓 Academic",
        "theme_light": "⬜ Minimal",
        "theme_emerald": "🌿 Nature",
        "theme_violet": "🎨 Creative",
        "theme_crimson": "🔥 Bold",
        "theme_graphite": "⚫ Graphite",
        "translate_ask": "🌐 <b>Translation</b>\n\nSend the text to translate:",
        "translate_target": "Which language should I translate into?",
        "translating": "🌐 Translating...",
        "thinking": "⏳ Working on it... This may take 30–90 seconds.",
        "doc_ready": "📄 Your document is ready!",
        "slides_ready": "📊 Your presentation is ready!",
        "slides_auto": "🤖 Slide layouts were chosen automatically by AI.",
        "error": "⚠️ Something went wrong. Please try again a bit later.",
        "no_key": (
            "🔑 The AI key is not configured.\n\n"
            "The administrator needs to add <code>ANTHROPIC_API_KEY</code> to the "
            "<code>.env</code> file."
        ),
        "no_credits": (
            "💳 The AI account balance is empty.\n\n"
            "The administrator needs to add credits at <code>console.anthropic.com</code> → "
            "<b>Plans &amp; Billing</b>. The AI will work again after topping up."
        ),
        "rate_limited": (
            "⏳ Request limit reached ({limit} per hour). "
            "Please wait a little and try again."
        ),
        "reset_ok": "🧹 Chat history cleared. Let's start fresh!",
        "cancelled": "❌ Cancelled.",
        "profile_missing": (
            "👤 <b>Profile</b>\n\n"
            "Let's fill in the details for the title page of your documents. "
            "Only 4 questions."
        ),
        "ask_name": "1/4. Send your full name (e.g. <i>Aziz Karimov</i>):",
        "ask_group": "2/4. Send your group (e.g. <i>101-AT</i>):",
        "ask_uni": "3/4. Send your university and faculty:",
        "ask_teacher": "4/4. Send your teacher's full name:",
        "profile_saved": "✅ Profile saved! Title pages will now be added to documents.",
        "profile_title": "👤 <b>Your profile</b>",
        "profile_edit": "✏️ Edit",
        "help": (
            "❓ <b>Help</b>\n\n"
            "<b>Commands:</b>\n"
            "/start — start over (language selection)\n"
            "/reset — clear chat history\n"
            "/lang — change language\n"
            "/profile — fill in or edit your profile\n"
            "/cancel — cancel the current action\n\n"
            "🌐 To change the language, press «🌐 Language» in the menu.\n\n"
            "<b>What I can do:</b>\n"
            "• Answer questions and explain topics\n"
            "• Create DOCX coursework, essays and theses\n"
            "• Build PPTX presentations in 6 templates with automatic layouts\n"
            "• Analyse PDF, DOCX, TXT and images\n"
            "• Translate into Uzbek, Russian and English\n\n"
            "<b>Tip:</b> the more precise the topic, the better the result."
        ),
        "unsupported_file": "❌ This file type is not supported. Send PDF, DOCX, TXT or an image.",
        "file_too_big": "❌ The file is too large. Send a file under 20 MB.",
        "file_empty": "❌ Could not read any text from the file. Try another file.",
        "file_reading": "📎 Reading the file...",
        "no_text": "Please send text.",
        "profile_need_name": "Please send your name as text.",
        "photo_default": "Explain what is written in this image and solve the task.",
    },
}

DOC_LABELS = {
    "mustaqil": {"uz": "Mustaqil ish", "ru": "Самостоятельная работа", "en": "Coursework"},
    "diplom": {"uz": "Diplom ishi", "ru": "Дипломная работа", "en": "Thesis"},
    "referat": {"uz": "Referat", "ru": "Реферат", "en": "Essay"},
}


def t(lang: str, key: str, **kwargs) -> str:
    lang = lang if lang in TEXTS else "uz"
    value = TEXTS[lang].get(key) or TEXTS["uz"].get(key, key)
    if kwargs:
        try:
            value = value.format(**kwargs)
        except (KeyError, IndexError):
            pass
    return value
