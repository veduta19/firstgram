
import telebot
import re
import html
import os
from dotenv import load_dotenv
from telebot import types
import random
import json
import urllib.request
import urllib.error
from bs4 import BeautifulSoup
# Завантаження токена з файлу .env
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

# Список із 5 футбольних запитань
questions = [
    {
        "question": "Скільки гравців однієї команди перебуває на полі?",
        "options": ["9", "10", "11", "12"],
        "answer": "11"
    },
    {
        "question": "Яка країна виграла Чемпіонат світу 2022 року?",
        "options": ["Франція", "Аргентина", "Бразилія", "Німеччина"],
        "answer": "Аргентина"
    },
    {
        "question": "Хто має прізвисько CR7?",
        "options": ["Ліонель Мессі", "Неймар", "Кріштіану Роналду", "Мбаппе"],
        "answer": "Кріштіану Роналду"
    },
    {
        "question": "Скільки хвилин триває основний час футбольного матчу?",
        "options": ["60", "80", "90", "100"],
        "answer": "90"
    },
    {
        "question": "Яка команда має прізвисько «Королівський клуб»?",
        "options": ["Барселона", "Реал Мадрид", "Челсі", "Баварія"],
        "answer": "Реал Мадрид"
    }
]

# Збереження результатів гравців
user_data = {}


# Команда старт
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    button = types.KeyboardButton("⚽ Відкрити головне меню")
    markup.add(button)

    bot.send_message(
        message.chat.id,
        "⚽ Вітаємо у VedBet!\n\n"
        "Тут ти зможеш робити віртуальні ставки "
        "на футбольні матчі, прогнозувати результати "
        "та заробляти віртуальні монети!\n\n"
        "Натискай кнопку нижче, щоб продовжити.",
        reply_markup=markup
    )
# Головне меню
@bot.message_handler(func=lambda message: message.text == "⚽ Відкрити головне меню")
def main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    markup.add(types.KeyboardButton("⚽ Віртуальні ставки"))
    markup.add(types.KeyboardButton("💰 Мій баланс"))
    markup.add(types.KeyboardButton("🎟️ Мої ставки"))
    markup.add(types.KeyboardButton("🏆 Футбольні ліги"))

    bot.send_message(
        message.chat.id,
        "⚽ Головне меню VedBet\n\n"
        "Обирай потрібний розділ:",
        reply_markup=markup
    )

# Команда допомоги
@bot.message_handler(commands=['help'])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "📖 Правила вікторини:\n\n"
        "/start — початок роботи\n"
        "/help — допомога\n"
        "/quiz — почати вікторину\n"
"/matches — актуальні футбольні матчі\n\n"
        "Відповідай на 5 запитань і набирай бали!"
    )


# Початок вікторини
@bot.message_handler(commands=['quiz'])
def start_quiz(message):
    user_id = message.from_user.id

    user_data[user_id] = {
        "questions": random.sample(questions, len(questions)),
        "current": 0,
        "score": 0
    }

    send_question(message.chat.id, user_id)


# Надсилання запитання
def send_question(chat_id, user_id):
    data = user_data[user_id]

    if data["current"] >= len(data["questions"]):
        bot.send_message(
            chat_id,
            f"🏁 Вікторину завершено!\n\n"
            f"Твій результат: {data['score']} із 5 правильних відповідей."
        )
        del user_data[user_id]
        return

    question = data["questions"][data["current"]]

    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True,
        one_time_keyboard=True
    )

    for option in question["options"]:
        markup.add(types.KeyboardButton(option))

    bot.send_message(
        chat_id,
        f"⚽ Запитання {data['current'] + 1}/5:\n\n"
        f"{question['question']}",
        reply_markup=markup
    )


# Перевірка відповіді
@bot.message_handler(func=lambda message: message.from_user.id in user_data)
def check_answer(message):
    user_id = message.from_user.id
    data = user_data[user_id]

    question = data["questions"][data["current"]]

    if message.text not in question["options"]:
        bot.send_message(
            message.chat.id,
            "Будь ласка, обери відповідь за допомогою кнопок."
        )
        return

    if message.text == question["answer"]:
        data["score"] += 1
        bot.send_message(message.chat.id, "✅ Правильно! Молодець!")
    else:
        bot.send_message(
            message.chat.id,
            f"❌ Неправильно! Правильна відповідь: {question['answer']}"
        )

    data["current"] += 1

    send_question(message.chat.id, user_id)


LEAGUES = {
    # Англія
    "eng.1": "🏴 Англія — Прем'єр-ліга",
    "eng.2": "🏴 Англія — Чемпіоншип",

    # Іспанія
    "esp.1": "🇪🇸 Іспанія — Ла Ліга",
    "esp.2": "🇪🇸 Іспанія — Сегунда",

    # Німеччина
    "ger.1": "🇩🇪 Німеччина — Бундесліга",
    "ger.2": "🇩🇪 Німеччина — 2. Бундесліга",

    # Італія
    "ita.1": "🇮🇹 Італія — Серія А",
    "ita.2": "🇮🇹 Італія — Серія B",

    # Франція
    "fra.1": "🇫🇷 Франція — Ліга 1",
    "fra.2": "🇫🇷 Франція — Ліга 2",

    # Нідерланди та Португалія
    "ned.1": "🇳🇱 Нідерланди — Ередивізі",
    "por.1": "🇵🇹 Португалія — Прімейра-ліга",

    # Інші європейські ліги
    "bel.1": "🇧🇪 Бельгія — Про-ліга",
    "sco.1": "🏴 Шотландія — Прем'єршип",
    "tur.1": "🇹🇷 Туреччина — Суперліга",
    "gre.1": "🇬🇷 Греція — Суперліга",
    "aut.1": "🇦🇹 Австрія — Бундесліга",
    "sui.1": "🇨🇭 Швейцарія — Суперліга",
    "den.1": "🇩🇰 Данія — Суперліга",
    "nor.1": "🇳🇴 Норвегія — Елітсерія",
    "swe.1": "🇸🇪 Швеція — Аллсвенскан",
    "pol.1": "🇵🇱 Польща — Екстракляса",
    "cze.1": "🇨🇿 Чехія — Перша ліга",
    "cro.1": "🇭🇷 Хорватія — Перша ліга",

    # Європейські кубки
    "uefa.champions": "🏆 Ліга чемпіонів",
    "uefa.europa": "🏆 Ліга Європи",
    "uefa.europa.conf": "🏆 Ліга конференцій",

    # Америка
    "usa.1": "🇺🇸 США — MLS",
    "mex.1": "🇲🇽 Мексика — Ліга MX",
    "bra.1": "🇧🇷 Бразилія — Серія A",
    "arg.1": "🇦🇷 Аргентина — Прімера",
    "col.1": "🇨🇴 Колумбія — Прімера А",
    "chi.1": "🇨🇱 Чилі — Прімера",
    "bra.2": "🇧🇷 Бразилія — Серія B",

    # Азія та Океанія
    "ksa.1": "🇸🇦 Саудівська Аравія — Про-ліга",
    "uae.1": "🇦🇪 ОАЕ — Чемпіонат",
    "qat.1": "🇶🇦 Катар — Чемпіонат",
    "jpn.1": "🇯🇵 Японія — J1-ліга",
    "kor.1": "🇰🇷 Південна Корея — K League 1",
    "aus.1": "🇦🇺 Австралія — A-League"
}



# Команда для вибору ліги
@bot.message_handler(commands=['matches'])
def show_matches(message):
    markup = types.InlineKeyboardMarkup(row_width=2)

    for league_id, league_name in LEAGUES.items():
        markup.add(
            types.InlineKeyboardButton(
                league_name,
                callback_data=f"matches:{league_id}"
            )
        )

    bot.send_message(
        message.chat.id,
        "⚽ Обери чемпіонат, матчі якого хочеш переглянути:",
        reply_markup=markup
    )

# Українські футбольні змагання
UKRAINE_MENU = {
    "ukr_upl": "🇺🇦 Українська Прем'єр-ліга",
    "ukr_u19": "⚽ Чемпіонат U19",
    "ukr_pfl": "🏆 Професійна футбольна ліга",
    "ukr_nlm": "🏆 Національна ліга майбутнього (НЛМ)"
}



# Меню українського футболу
@bot.message_handler(commands=['ukraine'])
def show_ukraine(message):
    markup = types.InlineKeyboardMarkup(row_width=1)

    for key, name in UKRAINE_MENU.items():
        markup.add(
            types.InlineKeyboardButton(
                name,
                callback_data=f"ukraine:{key}"
            )
        )

    bot.send_message(
        message.chat.id,
        "🇺🇦 Обери українське футбольне змагання:",
        reply_markup=markup
    )


# Обробка вибору українського змагання
@bot.callback_query_handler(func=lambda call: call.data.startswith("ukraine:"))
def ukraine_selection(call):
    competition = call.data.split(":")[1]

    if competition == "ukr_upl":
        text = (
            "🇺🇦 Українська Прем'єр-ліга\n\n"
            "Тут будуть календар матчів, результати, "
            "турнірна таблиця та бомбардири."
        )

    elif competition == "ukr_u19":
        text = (
            "⚽ Чемпіонат U19\n\n"
            "Тут будуть календар матчів, результати, "
            "турнірна таблиця та бомбардири."
        )

    elif competition == "ukr_pfl":
        text = (
            "🏆 Професійна футбольна ліга\n\n"
            "Тут будуть матчі Першої та Другої ліг, "
            "результати й турнірні таблиці."
        )

    elif competition == "ukr_nlm":
        text = (
            "🏆 Національна ліга майбутнього\n\n"
            "Тут будуть дивізіони, вікові категорії, "
            "календар матчів, результати та таблиці."
        )

    else:
        bot.answer_callback_query(call.id, "Невідомий турнір")
        return

    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, text)

# Перевірка календаря матчів УПЛ
@bot.message_handler(commands=['testupl'])
def test_upl(message):
    url = "https://upl.ua/ua/tournaments/games"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            html = response.read().decode("utf-8", errors="ignore")

        soup = BeautifulSoup(html, "html.parser")
        page_text = soup.get_text(" ", strip=True)

        if "UPL" not in page_text:
            bot.send_message(message.chat.id, "Матчі УПЛ не знайдено.")
            return

        result = "⚽ ТЕКСТ КАЛЕНДАРЯ УПЛ:\n\n"
        result += page_text[:3500]

        bot.send_message(message.chat.id, result)

    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Помилка: {e}")



# Тест отримання календаря U19
@bot.message_handler(commands=['testu19'])
def test_u19(message):
    url = "https://u19.uaf.ua/tournaments/natsionalna-liha-u19"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            page_html = response.read().decode("utf-8")

        soup = BeautifulSoup(page_html, "html.parser")
        tables = soup.find_all("table")

        for i, table in enumerate(tables):
            table_text = table.get_text(" ", strip=True)

            bot.send_message(
                message.chat.id,
                f"📋 ТАБЛИЦЯ {i + 1}:\n{table_text[:700]}"
            )

        page_text = soup.get_text(" ", strip=True)

        if "Шахтар Донецьк" not in page_text:
            bot.send_message(
                message.chat.id,
                "❌ Календар U19 не знайдено в HTML сторінки."
            )
            return

        result = "⚽ ТЕСТ КАЛЕНДАРЯ U19:\n\n"
        result += page_text[:3000]

        bot.send_message(message.chat.id, result)

    except Exception as e:
        bot.send_message(
            message.chat.id,
            f"❌ Помилка отримання U19: {e}"
        )


# Отримання матчів обраної ліги
@bot.callback_query_handler(func=lambda call: call.data.startswith("matches:"))
def get_matches(call):
    league_id = call.data.split(":")[1]

    if league_id not in LEAGUES:
        bot.answer_callback_query(call.id, "Невідома ліга")
        return

    bot.answer_callback_query(call.id, "Завантажую матчі...")

    url = (
        "https://site.api.espn.com/apis/site/v2/sports/soccer/"
        + league_id + "/scoreboard"
    )

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))

        events = data.get("events", [])

        if not events:
            bot.send_message(
                call.message.chat.id,
                f"⚽ Зараз немає доступних матчів:\n{LEAGUES[league_id]}"
            )
            return

        result = f"{LEAGUES[league_id]}\n\n"

        for event in events[:8]:
            competitions = event.get("competitions", [])

            if not competitions:
                continue

            competition = competitions[0]
            teams = competition.get("competitors", [])

            home = next(
                (t for t in teams if t.get("homeAway") == "home"),
                None
            )
            away = next(
                (t for t in teams if t.get("homeAway") == "away"),
                None
            )

            if not home or not away:
                continue

            home_name = home.get("team", {}).get("displayName", "Невідомо")
            away_name = away.get("team", {}).get("displayName", "Невідомо")

            home_score = home.get("score", "-")
            away_score = away.get("score", "-")

            status = event.get("status", {}).get("type", {})
            match_status = status.get("shortDetail", "Статус невідомий")

            venue = competition.get("venue", {})
            venue_name = venue.get("fullName", "Немає інформації")

            address = venue.get("address", {})
            city = address.get("city", "Невідомо")
            country = address.get("country", "")

            stadium_location = city
            if country:
                stadium_location += ", " + country

            match_date = event.get("date", "Немає інформації")

            result += (
                f"⚽ {home_name} — {away_name}\n"
                f"📊 Рахунок: {home_score} : {away_score}\n"
                f"🕒 Статус: {match_status}\n"
                f"📅 Дата: {match_date}\n"
                f"🏟 Стадіон: {venue_name}\n"
                f"📍 Місто: {stadium_location}\n"
            )

            attendance = competition.get("attendance")
            if attendance:
                result += f"👥 Глядачі: {attendance:,}\n"

            officials = competition.get("officials", [])
            if officials:
                referee = officials[0].get("displayName", "Невідомо")
                result += f"👨‍⚖️ Суддя: {referee}\n"

            result += "\n--------------------\n\n"

        if result == f"{LEAGUES[league_id]}\n\n":
            result = "Не вдалося отримати інформацію про матчі."

        bot.send_message(
            call.message.chat.id,
            result
        )

    except urllib.error.URLError:
        bot.send_message(
            call.message.chat.id,
            "❌ Не вдалося підключитися до футбольного API."
        )

    except Exception as error:
        print("Помилка матчів:", error)
        bot.send_message(
            call.message.chat.id,
            "❌ Сталася помилка під час отримання матчів."
        )

# Отримання турнірної таблиці УПЛ
@bot.message_handler(commands=['upltable'])
def show_upl_table(message):
    url = "https://upl.ua/ua/tournaments/championship?id=432&tab=table"

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            html = response.read().decode("utf-8", errors="ignore")

        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")

        target_table = None

        for table in soup.find_all("table"):
            headers = [
                cell.get_text(" ", strip=True)
                for cell in table.find_all("th")
            ]

            if "Команда" in headers and "Місце" in headers:
                target_table = table
                break

        if target_table is None:
            bot.send_message(
                message.chat.id,
                "⚠️ Не вдалося знайти турнірну таблицю на сайті УПЛ."
            )
            return

        result = "🇺🇦 ТУРНІРНА ТАБЛИЦЯ УПЛ\n\n"

        for row in target_table.find_all("tr"):
            cells = row.find_all("td")

            if len(cells) < 10:
                continue

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            result += (
                f"{values[0]}. {values[1]}\n"
                f"І:{values[2]} | В:{values[3]} | "
                f"Н:{values[4]} | П:{values[5]}\n"
                f"Голи: {values[6]}:{values[7]} "
                f"| РМ: {values[8]} | Очки: {values[9]}\n\n"
            )

        if result == "🇺🇦 ТУРНІРНА ТАБЛИЦЯ УПЛ\n\n":
            bot.send_message(
                message.chat.id,
                "⚠️ Таблицю знайдено, але рядки команд не вдалося прочитати."
            )
            return

        bot.send_message(message.chat.id, result)

    except Exception as e:
        bot.send_message(
            message.chat.id,
            f"❌ Помилка отримання таблиці УПЛ:\n{e}"
        )
        
# Оформлений календар матчів УПЛ
@bot.message_handler(commands=['uplmatches'])
def upl_matches(message):
    url = "https://upl.ua/ua/tournaments/games"

    clubs = [
        "Лівий Берег", "Чорноморець", "Епіцентр",
        "Полісся", "Шахтар", "Динамо", "Карпати",
        "Харків", "Буковина", "Колос", "Кривбас",
        "Кудрівка", "Оболонь", "Верес", "Зоря", "ЛНЗ"
    ]

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            page = response.read().decode("utf-8", errors="ignore")

        soup = BeautifulSoup(page, "html.parser")
        page_text = soup.get_text(" ", strip=True)

        dates = list(re.finditer(
            r'(?:Пн|Вт|Ср|Чт|Пт|Сб|Нд),\s*\d{2}\.\d{2}\.\d{4}',
            page_text
        ))

        club_pattern = "|".join(
            re.escape(club)
            for club in sorted(clubs, key=len, reverse=True)
        )

        match_pattern = re.compile(
            rf'UPL\s+(\d+)\s+({club_pattern})\s+'
            rf'(\d{{1,2}}\s*:\s*\d{{1,2}})\s+'
            rf'({club_pattern})'
            rf'(.*?)(?=\s+(?:UPL|UPL2|U19)\s+\d+\s+|$)'
        )

        result = "🇺🇦 <b>УКРАЇНСЬКА ПРЕМ'ЄР-ЛІГА</b>\n"
        result += "⚽ <i>Календар матчів</i>\n\n"

        found = 0

        for i, date_match in enumerate(dates):
            start = date_match.end()
            end = dates[i + 1].start() if i + 1 < len(dates) else len(page_text)

            section = page_text[start:end]
            matches = list(match_pattern.finditer(section))

            if not matches:
                continue

            result += f"📅 <b>{html.escape(date_match.group())}</b>\n"

            for match in matches:
                round_number = match.group(1)
                home = match.group(2)
                score_or_time = match.group(3)
                away = match.group(4)
                stadium = match.group(5).strip()

                if re.fullmatch(r'\d{2}:\d{2}', score_or_time):
                    status = "🕒 Заплановано"
                    score_text = score_or_time
                else:
                    status = "🏁 Завершено"
                    score_text = score_or_time

                result += (
                    f"🏆 <b>{round_number} тур</b>\n"
                    f"<b>{html.escape(home)}</b> "
                    f"⚽ <b>{html.escape(score_text)}</b> ⚽ "
                    f"<b>{html.escape(away)}</b>\n"
                    f"{status}\n"
                )

                if stadium:
                    result += f"🏟 {html.escape(stadium)}\n"

                result += "\n"
                found += 1

        if found == 0:
            bot.send_message(
                message.chat.id,
                "На жаль, матчі УПЛ не вдалося знайти."
            )
            return

        result += "━━━━━━━━━━━━━━\n"
        result += "🔄 Дані отримані з офіційного сайту УПЛ"

        # Надсилаємо повідомлення частинами,
        # щоб не перевищити обмеження Telegram.
        while result:
            if len(result) <= 4000:
                chunk = result
                result = ""
            else:
                split_at = result.rfind("\n\n", 0, 4000)
                if split_at == -1:
                    split_at = 4000

                chunk = result[:split_at]
                result = result[split_at:].lstrip()

            bot.send_message(
                message.chat.id,
                chunk,
                parse_mode="HTML"
            )

    except Exception as e:
        bot.send_message(
            message.chat.id,
            f"❌ Помилка отримання календаря: {e}"
        )



# Запуск бота
print("Футбольна вікторина запущена!")
bot.infinity_polling()

