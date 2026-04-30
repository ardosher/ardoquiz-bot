import sqlite3
import random
import string
from config import DB_NAME


def init_db():
    """Database jadvallarini yaratish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Foydalanuvchilar jadvali
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            referred_by INTEGER,
            total_score INTEGER DEFAULT 0,
            is_pro INTEGER DEFAULT 0,
            last_ad_seen TEXT,
            pro_expiry TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )

    # Oyunlar jadvali
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            creator_id INTEGER,
            game_code TEXT UNIQUE,
            subject TEXT,
            difficulty TEXT,
            status TEXT DEFAULT 'waiting',
            current_question INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )

    # Oyunchilar jadvali
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER,
            user_id INTEGER,
            username TEXT,
            score INTEGER DEFAULT 0,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (game_id) REFERENCES games(id)
        )
    """
    )

    # Savollar jadvali
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            question_text TEXT UNIQUE,
            option_a TEXT,
            option_b TEXT,
            option_c TEXT,
            option_d TEXT,
            correct_answer TEXT,
            UNIQUE(question_text)
        )
    """
    )

    # Natijalar jadvali
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER,
            user_id INTEGER,
            username TEXT,
            score INTEGER,
            total_questions INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (game_id) REFERENCES games(id)
        )
    """
    )

    # Reklamalar jadvali
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT, -- 'text', 'photo', 'video'
            content TEXT, -- file_id yoki matn
            caption TEXT  -- rasm/video uchun matn
        )
    """
    )

    # Savollarni to'ldirish
    add_default_questions(cursor)

    conn.commit()
    conn.close()


def add_default_questions(cursor):
    """Standart savollarni qo'shish"""

    # Matematika savollari
    math_questions = [
        ("matematika", "2 + 2 = ?", "3", "4", "5", "6", "B"),
        ("matematika", "5 * 5 = ?", "20", "25", "30", "35", "B"),
        ("matematika", "10 - 3 = ?", "5", "6", "7", "8", "C"),
        ("matematika", "100 / 4 = ?", "20", "25", "30", "35", "B"),
        ("matematika", "3 + 7 * 2 = ?", "17", "20", "14", "24", "A"),
        ("matematika", "15 - 8 = ?", "5", "6", "7", "8", "C"),
        ("matematika", "6 * 7 = ?", "36", "42", "48", "54", "B"),
        ("matematika", "81 / 9 = ?", "7", "8", "9", "10", "C"),
        ("matematika", "12 + 15 = ?", "25", "26", "27", "28", "C"),
        ("matematika", "20 - 12 = ?", "6", "7", "8", "9", "C"),
    ]

    # Ona tili savollari
    language_questions = [
        (
            "ona_tili",
            "O'zbek tiliga qachon davlat tili maqomi berilgan?",
            "1989-yil 21-oktabr",
            "1991-yil 1-sentabr",
            "1992-yil 8-dekabr",
            "1990-yil 20-iyun",
            "A",
        ),
        ("ona_tili", "Qaysi so'z ot?", "yugurmoq", "kitob", "yaxshi", "tez", "B"),
        (
            "ona_tili",
            "Ega va kesim gapning qaysi bo'laklari?",
            "Ikkinchi darajali",
            "Bosh bo'laklar",
            "Undalma",
            "Kirish so'zlar",
            "B",
        ),
        (
            "ona_tili",
            "Qaysi gapda sifat qo'llangan?",
            "U tez keldi",
            "Chiroyli gul",
            "Kitob o'qidi",
            "Besh baho",
            "B",
        ),
        (
            "ona_tili",
            "Ko'plik qo'shimchasini ko'rsating:",
            "-lar",
            "-chi",
            "-dosh",
            "-zor",
            "A",
        ),
        ("ona_tili", "Sifat nima?", "Harakat", "Belgi", "Son-sanoq", "Ism", "B"),
        (
            "ona_tili",
            "Fe'lning so'rog'ini toping:",
            "Nima qildi?",
            "Kim?",
            "Qanday?",
            "Qayerda?",
            "A",
        ),
        ("ona_tili", "O'zbek alifbosida nechta harf bor?", "26", "29", "30", "32", "B"),
        (
            "ona_tili",
            "Asosiy bo'g'in hosil qiluvchi tovush?",
            "Undosh",
            "Unli",
            "Juftlangan",
            "Jarangsiz",
            "B",
        ),
        (
            "ona_tili",
            "Yordamchi so'z turkumi qaysi?",
            "Bog'lovchi",
            "Ot",
            "Sifat",
            "Fe'l",
            "A",
        ),
    ]

    # Tarix savollari
    history_questions = [
        (
            "tarix",
            "Amir Temur qachon tug'ilgan?",
            "1336-yil",
            "1342-yil",
            "1330-yil",
            "1405-yil",
            "A",
        ),
        (
            "tarix",
            "Zahiriddin Muhammad Bobur qaysi sulola asoschisi?",
            "Temuriylar",
            "Boburiylar",
            "Shayboniylar",
            "Somoniylar",
            "B",
        ),
        (
            "tarix",
            "Alisher Navoiy qaysi asrda yashagan?",
            "XIV asr",
            "XV asr",
            "XVI asr",
            "XIII asr",
            "B",
        ),
        (
            "tarix",
            "Ikkinchi jahon urushi qachon tugagan?",
            "1941",
            "1943",
            "1945",
            "1950",
            "C",
        ),
        (
            "tarix",
            "Eng qadimgi odamlar qayerda paydo bo'lgan?",
            "Osiyo",
            "Yevropa",
            "Afrika",
            "Amerika",
            "C",
        ),
        (
            "tarix",
            "Mirzo Ulug'bek kim edi?",
            "Shoir",
            "Sarkarda",
            "Astronom",
            "Rassom",
            "C",
        ),
        (
            "tarix",
            "Jaloliddin Manguberdi qaysi davlat hukmdori edi?",
            "Xorazmshohlar",
            "Qoraxoniylar",
            "G'aznaviylar",
            "Safforiylar",
            "A",
        ),
        (
            "tarix",
            "Buyuk ipak yo'li qayerlarni bog'lagan?",
            "Sharq va G'arbni",
            "Shimol va Janubni",
            "faqat O'rta Osiyoni",
            "faqat Hindistonni",
            "A",
        ),
        (
            "tarix",
            "Qachon O'zbekiston mustaqillikka erishgan?",
            "1990",
            "1991",
            "1992",
            "1993",
            "B",
        ),
        (
            "tarix",
            "Qadimgi Misr piramidalari nima vazifani bajargan?",
            "Saroy",
            "Qabr",
            "Bozor",
            "Kutubxona",
            "B",
        ),
    ]

    # Ingliz tili savollari
    english_questions = [
        ("ingliz_tili", "I ___ a student.", "am", "is", "are", "be", "A"),
        (
            "ingliz_tili",
            "Which one is a fruit?",
            "Carrot",
            "Apple",
            "Onion",
            "Potato",
            "B",
        ),
        ("ingliz_tili", "Opposite of 'Big'?", "Small", "Large", "Tall", "Long", "A"),
        (
            "ingliz_tili",
            "He ___ to school everyday.",
            "go",
            "goes",
            "going",
            "gone",
            "B",
        ),
        (
            "ingliz_tili",
            "We ___ football yesterday.",
            "play",
            "played",
            "playing",
            "plays",
            "B",
        ),
        (
            "ingliz_tili",
            "How many letters in English alphabet?",
            "24",
            "26",
            "28",
            "30",
            "B",
        ),
        (
            "ingliz_tili",
            "What is the capital of UK?",
            "New York",
            "London",
            "Paris",
            "Berlin",
            "B",
        ),
        ("ingliz_tili", "Which is a verb?", "Table", "Run", "Blue", "Fast", "B"),
        (
            "ingliz_tili",
            "She is ___ than me.",
            "tall",
            "taller",
            "tallest",
            "more tall",
            "B",
        ),
        ("ingliz_tili", "___ you like pizza?", "Do", "Does", "Is", "Are", "A"),
    ]

    # Boshqa fanlar savollari
    general_questions = [
        (
            "boshqa",
            "Dunyodagi eng katta okean?",
            "Atlantika",
            "Tinch",
            "Hind",
            "Shimoliy",
            "B",
        ),
        ("boshqa", "Qancha yil bir asr?", "10", "50", "100", "1000", "C"),
        ("boshqa", "Inson tanasida qancha suyak bor?", "106", "206", "306", "406", "B"),
        ("boshqa", "Suvning formulasi?", "H2O", "CO2", "O2", "NaCl", "A"),
        (
            "boshqa",
            "Eng tez yuguradigan hayvon?",
            "sher",
            "gepard",
            "tulki",
            "quyon",
            "B",
        ),
        ("boshqa", "Qancha qit'a bor?", "5", "6", "7", "8", "C"),
        (
            "boshqa",
            "Dunyodagi eng baland tog'?",
            "K2",
            "Everest",
            "Lenin",
            "Pamiro-Oloy",
            "B",
        ),
        (
            "boshqa",
            "Yorug'lik tezligi qancha?",
            "300 000 km/s",
            "100 000 km/s",
            "500 000 km/s",
            "1 mln km/s",
            "A",
        ),
        (
            "boshqa",
            "Inson miyasining necha foizi suvdan iborat?",
            "50%",
            "75%",
            "90%",
            "30%",
            "B",
        ),
        ("boshqa", "Eng katta sayyora?", "Yer", "Mars", "Yupiter", "Saturn", "C"),
    ]

    all_questions = (
        math_questions
        + language_questions
        + history_questions
        + english_questions
        + general_questions
    )

    for q in all_questions:
        cursor.execute(
            """
            INSERT OR IGNORE INTO questions
            (subject, question_text, option_a, option_b, option_c, option_d, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            q,
        )


def generate_game_code():
    """Kod generatsiya qilish"""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def add_user(user_id, username=None, first_name=None, referred_by=None):
    """Foydalanuvchini qo'shish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT OR IGNORE INTO users (user_id, username, first_name, referred_by)
        VALUES (?, ?, ?, ?)
    """,
        (user_id, username, first_name, referred_by),
    )
    conn.commit()
    conn.close()


def get_user(user_id):
    """Foydalanuvchi ma'lumotlarini olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def add_global_score(user_id, score):
    """Foydalanuvchining umumiy balliga ball qo'shish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET total_score = total_score + ? WHERE user_id = ?",
        (score, user_id),
    )
    conn.commit()
    conn.close()


def reward_referrer(referrer_id, bonus=50):
    """Taklif qilgan odamga ball berish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET total_score = total_score + ? WHERE user_id = ?",
        (bonus, referrer_id),
    )
    conn.commit()
    conn.close()


def set_user_pro(user_id):
    """Foydalanuvchini PRO qilish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_pro = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def get_non_pro_users():
    """PRO bo'lmagan barcha foydalanuvchilarni olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE is_pro = 0")
    result = [row[0] for row in cursor.fetchall()]
    conn.close()
    return result


def create_game(creator_id, subject, difficulty):
    """Oyun yaratish"""
    game_code = generate_game_code()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO games (creator_id, game_code, subject, difficulty, status)
        VALUES (?, ?, ?, ?, 'waiting')
    """,
        (creator_id, game_code, subject, difficulty),
    )
    game_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return game_id, game_code


def get_game_by_code(game_code):
    """Oyunni kod bo'yicha topish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM games WHERE game_code = ?", (game_code,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_game_by_id(game_id):
    """Oyunni ID bo'yicha topish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM games WHERE id = ?", (game_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_top_users(limit=10):
    """Eng yuqori ball to'plagan foydalanuvchilarni olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT first_name, total_score FROM users ORDER BY total_score DESC LIMIT ?",
        (limit,),
    )
    result = cursor.fetchall()
    conn.close()
    return result


def add_player(game_id, user_id, username):
    """Oyunchini qo'shish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO players (game_id, user_id, username, score)
        VALUES (?, ?, ?, 0)
    """,
        (game_id, user_id, username),
    )
    conn.commit()
    conn.close()


def get_players(game_id):
    """Oyunchilarni olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM players WHERE game_id = ?", (game_id,))
    result = cursor.fetchall()
    conn.close()
    return result


def get_players_count(game_id):
    """Oyunchilar sonini olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM players WHERE game_id = ?", (game_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0


def get_questions_by_subject(subject, limit=10):
    """Fan bo'yicha savollarni olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT * FROM questions WHERE subject = ? ORDER BY RANDOM() LIMIT ?
    """,
        (subject, limit),
    )
    result = cursor.fetchall()
    conn.close()
    return result


def update_score(game_id, user_id, score):
    """Oyunchi ballini yangilash"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE players SET score = ? WHERE game_id = ? AND user_id = ?
    """,
        (score, game_id, user_id),
    )
    conn.commit()
    conn.close()


def get_player_score(game_id, user_id):
    """Oyunchi ballini olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT score FROM players WHERE game_id = ? AND user_id = ?",
        (game_id, user_id),
    )
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0


def save_result(game_id, user_id, username, score, total_questions):
    """Natijani saqlash"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO results (game_id, user_id, username, score, total_questions)
        VALUES (?, ?, ?, ?, ?)
    """,
        (game_id, user_id, username, score, total_questions),
    )
    conn.commit()
    conn.close()


def get_game_results(game_id):
    """Oyun natijalarini olish"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT username, score, total_questions FROM results
        WHERE game_id = ? ORDER BY score DESC
    """,
        (game_id,),
    )
    result = cursor.fetchall()
    conn.close()
    return result


def update_game_status(game_id, status):
    """Oyun holatini yangilash"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE games SET status = ? WHERE id = ?", (status, game_id))
    conn.commit()
    conn.close()


def update_current_question(game_id, question_num):
    """Joriy savol raqamini yangilash"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE games SET current_question = ? WHERE id = ?", (question_num, game_id)
    )
    conn.commit()
    conn.close()


def is_player_in_game(game_id, user_id):
    """Foydalanuvchi oyinda bormi?"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM players WHERE game_id = ? AND user_id = ?", (game_id, user_id)
    )
    result = cursor.fetchone()
    conn.close()
    return result is not None


def add_ad(ad_type, content, caption=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO ads (type, content, caption) VALUES (?, ?, ?)",
        (ad_type, content, caption),
    )
    conn.commit()
    conn.close()


def get_all_ads():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ads")
    res = cursor.fetchall()
    conn.close()
    return res


def delete_ad(ad_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ads WHERE id = ?", (ad_id,))
    conn.commit()
    conn.close()


def get_random_ad():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ads ORDER BY RANDOM() LIMIT 1")
    res = cursor.fetchone()
    conn.close()
    return res


def update_user_ad_time(user_id, date_str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET last_ad_seen = ? WHERE user_id = ?", (date_str, user_id)
    )
    conn.commit()
    conn.close()


def get_ad_by_id(ad_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ads WHERE id = ?", (ad_id,))
    res = cursor.fetchone()
    conn.close()
    return res
