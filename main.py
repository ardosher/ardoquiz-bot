import asyncio
import logging
import random
from datetime import datetime
from aiogram import Bot, Dispatcher, Router, types
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    InlineQuery,
)
from config import API_TOKEN, ADMIN_ID, CARD_NUMBER
import database as db

# Logging sozlamalari
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot va Dispatcher
bot = Bot(token=API_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
router = Router()


# FSM holatlari
class GameStates(StatesGroup):
    selecting_mode = State()
    selecting_subject = State()
    selecting_difficulty = State()
    waiting_for_start = State()
    answering = State()
    viewing_results = State()


class ProStates(StatesGroup):
    selecting_plan = State()
    waiting_for_receipt = State()


class AdminStates(StatesGroup):
    waiting_for_ad_content = State()
    editing_ad_content = State()
    waiting_for_broadcast = State()


# Global o'zgaruvchilar
user_games = {}  # user_id -> game_id
game_questions = {}  # game_id -> list of questions
game_answers = {}  # (game_id, question_num) -> {user_id: answer}


# Bosh menu keyboard
def get_main_menu(user_id=None):
    keyboard = [
        [KeyboardButton(text="🎮 O'yin boshlash")],
        [
            KeyboardButton(text="👤 Mening profilim"),
            KeyboardButton(text="💎 Pro sotib olish"),
        ],
        [KeyboardButton(text="🏆 Global Reyting")],
    ]
    if user_id == ADMIN_ID:
        keyboard.append([KeyboardButton(text="⚙️ Admin Panel")])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_admin_keyboard():
    keyboard = [
        [
            InlineKeyboardButton(
                text="➕ Reklama qo'shish", callback_data="admin_add_ad"
            )
        ],
        [
            InlineKeyboardButton(
                text="list Reklamalarni boshqarish", callback_data="admin_list_ads"
            )
        ],
        [
            InlineKeyboardButton(
                text="📢 Xabar yuborish (Hamma)", callback_data="admin_broadcast"
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# Pro tariflar keyboard
def get_pro_plans_keyboard(user_points=0):
    keyboard = [
        [
            InlineKeyboardButton(
                text="1 oylik - 20,000 so'm / 1,000 ball",
                callback_data="buy_pro_1month",
            )
        ],
        [
            InlineKeyboardButton(
                text="3 oylik - 50,000 so'm / 2,500 ball",
                callback_data="buy_pro_3month",
            )
        ],
        [
            InlineKeyboardButton(
                text="Abadiy - 150,000 so'm / 7,000 ball",
                callback_data="buy_pro_lifetime",
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# Fanlar keyboard
def get_subjects_keyboard():
    keyboard = [
        [
            InlineKeyboardButton(
                text="📐 Matematika", callback_data="subject_matematika"
            )
        ],
        [
            InlineKeyboardButton(text="📝 Ona tili", callback_data="subject_ona_tili"),
            InlineKeyboardButton(text="📜 Tarix", callback_data="subject_tarix"),
        ],
        [
            InlineKeyboardButton(
                text="🇬🇧 Ingliz tili", callback_data="subject_ingliz_tili"
            )
        ],
        [InlineKeyboardButton(text="🌍 Boshqa fanlar", callback_data="subject_boshqa")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# Rejimlar keyboard
def get_modes_keyboard():
    keyboard = [
        [InlineKeyboardButton(text="👤 Yolg'iz o'ynash", callback_data="mode_solo")],
        [InlineKeyboardButton(text="👥 Do'stlar bilan", callback_data="mode_friend")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# Qiyinlik keyboard
def get_difficulty_keyboard():
    keyboard = [
        [InlineKeyboardButton(text="🟢 Oson", callback_data="difficulty_oson")],
        [InlineKeyboardButton(text="🟡 O'rtacha", callback_data="difficulty_ortacha")],
        [InlineKeyboardButton(text="🔴 Qiyin", callback_data="difficulty_qiyin")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


# Boshlash tugmasi
def get_start_game_keyboard(game_code):
    keyboard = [
        [
            InlineKeyboardButton(
                text="🎯 O'yinni boshlash", callback_data=f"start_game_{game_code}"
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


@router.message(Command("start"), StateFilter("*"))
async def cmd_start(message: types.Message, state: FSMContext):
    """Botga /start buyrug'i berilganda"""
    await state.clear()
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    # Link orqali kelganmi?
    text = message.text
    referred_by = None

    if " " in text:
        args = text.split(" ")[1]
        if args.startswith("ref_"):
            try:
                referred_by = int(args.replace("ref_", ""))
                if referred_by != user_id:
                    if not db.get_user(user_id):
                        db.reward_referrer(referred_by, 50)
                        try:
                            await bot.send_message(
                                referred_by,
                                "🎉 Do'stingiz qo'shildi! Sizga 50 ball berildi.",
                            )
                        except:
                            pass
            except:
                pass
        else:
            try:
                game_code = args
                game = db.get_game_by_code(game_code)

                if game:
                    # O'yin holatini tekshirish
                    if game[5] != "waiting":
                        await message.answer(
                            "<b>Oyinga kech qoldingiz afsus!</b>\n\nAgar hohlasangiz 'O'yin boshlash' tugmasi orqali o'z o'yiningizni yarating.",
                            reply_markup=get_main_menu(user_id),
                        )
                        return

                    game_id = game[0]
                    # O'yinchini qo'shish
                    if not db.is_player_in_game(game_id, user_id):
                        db.add_player(game_id, user_id, username)
                        players = db.get_players(game_id)

                        # Yaratuvchiga xabar yuborish
                        creator_id = game[1]
                        try:
                            await bot.send_message(
                                creator_id,
                                f"<tg-emoji emoji-id='5465355447103332151'>✅</tg-emoji> 1 ta foydalanuvchi o'yinga qo'shildi!\n"
                                f"Hozirgi o'yinchilar soni: {len(players)}",
                            )
                        except:
                            pass

                        await message.answer(
                            f"<tg-emoji emoji-id='5253742260054409879'>🎮</tg-emoji> <b>O'yinga qo'shildingiz!</b>\n\n"
                            f"Kod: {game_code}\n"
                            f"Fan: {game[3]}\n"
                            f"Qiyinlik: {game[4]}\n\n"
                            f"O'yinchilar: {len(players)} ta\n\n"
                            f"O'yinni boshlash tugmasini kutib turing...",
                            reply_markup=get_main_menu(user_id),
                        )
                    else:
                        await message.answer(
                            "Siz allaqachon bu o'yinda ishtirok etmoqdasiz!",
                            reply_markup=get_main_menu(),
                        )
                    return
            except:
                pass

    # Foydalanuvchini databasega qo'shish
    db.add_user(user_id, username, message.from_user.first_name, referred_by)

    await message.answer(
        f"<tg-emoji emoji-id='5432033008118331165'>🎮</tg-emoji> <b>Assalomu alaykum, {message.from_user.first_name}!</b>\n\n"
        f"<tg-emoji emoji-id='5432033008118331165'>🎯</tg-emoji> Quiz Botga xush kelibsiz!\n\n"
        f"Quyidagi tugmani bosing:",
        reply_markup=get_main_menu(user_id),
    )


@router.message(StateFilter("*"), lambda message: message.text == "👤 Mening profilim")
async def view_profile(message: types.Message, state: FSMContext):
    await state.clear()
    user = db.get_user(message.from_user.id)
    if user:
        bot_info = await bot.get_me()
        status = "💎 PRO" if user[5] == 1 else "🆓 Oddiy"
        ref_link = f"https://t.me/{bot_info.username}?start=ref_{user[0]}"
        text = (
            f"<tg-emoji emoji-id='5328223745232152661'>👤</tg-emoji> <b>Sizning profilingiz</b>\n\n"
            f"<tg-emoji emoji-id='5449575522425574577'>🆔</tg-emoji> ID: <code>{user[0]}</code>\n"
            f"<tg-emoji emoji-id='5328223745232152661'>👤</tg-emoji> Ism: {user[2]}\n"
            f"<tg-emoji emoji-id='5429402506639115783'>🏆</tg-emoji> Umumiy ball: {user[4]}\n"
            f"<tg-emoji emoji-id='5449575522425574577'>🌟</tg-emoji> Holati: {status}\n"
            f"🔗 <b>Sizning taklif havolangiz:</b>\n<code>{ref_link}</code>\n"
            f"<i>Har bir taklif qilingan do'st uchun 50 ball beriladi!</i>"
        )
        await message.answer(text, reply_markup=get_main_menu(message.from_user.id))
    else:
        await message.answer("Profil topilmadi. Iltimos /start bosing.")


@router.message(StateFilter("*"), lambda message: message.text == "🏆 Global Reyting")
async def view_ranking(message: types.Message):
    top_users = db.get_top_users(10)
    if not top_users:
        await message.answer("Hozircha reyting bo'sh.")
        return

    text = "🏆 <b>TOP 10 FOYDALANUVCHILAR</b>\n\n"
    for i, (name, score) in enumerate(top_users, 1):
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        text += f"{medal} {name} - <b>{score} ball</b>\n"

    await message.answer(text, reply_markup=get_main_menu(message.from_user.id))


@router.message(StateFilter("*"), lambda message: message.text == "💎 Pro sotib olish")
async def buy_pro_start(message: types.Message, state: FSMContext):
    await state.clear()
    user = db.get_user(message.from_user.id)
    points = user[4] if user else 0

    await message.answer(
        "<tg-emoji emoji-id='5449575522425574577'>💎</tg-emoji> <b>PRO obunaning afzalliklari:</b>\n\n"
        "1. Cheksiz savollar (30-50 tagacha)\n"
        "2. Maxsus murakkab fanlar\n"
        "3. Reklamasiz o'yinlar\n\n"
        f"Sizning ballaringiz: {points} ta\n\n"
        "Tarifni tanlang:",
        reply_markup=get_pro_plans_keyboard(points),
    )
    await state.set_state(ProStates.selecting_plan)


@router.callback_query(
    StateFilter(ProStates.selecting_plan), lambda c: c.data.startswith("buy_pro_")
)
async def process_pro_plan(callback: types.CallbackQuery, state: FSMContext):
    plan = callback.data.split("_")[2]
    costs = {"1month": 1000, "3month": 2500, "lifetime": 7000}
    cost = costs.get(plan, 0)

    await state.update_data(selected_plan=plan, point_cost=cost)

    keyboard = [
        [
            InlineKeyboardButton(
                text="💳 Karta orqali to'lash", callback_data="pay_with_card"
            )
        ],
        [
            InlineKeyboardButton(
                text=f"🪙 Ballar orqali ( {cost} ball )",
                callback_data="pay_with_points",
            )
        ],
    ]
    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

    await callback.message.edit_text(
        f"<tg-emoji emoji-id='5449575522425574577'>💳</tg-emoji> <b>To'lov usulini tanlang:</b>",
        reply_markup=markup,
    )


@router.callback_query(
    StateFilter(ProStates.selecting_plan), lambda c: c.data == "pay_with_card"
)
async def pay_card(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        f"<tg-emoji emoji-id='5449575522425574577'>💳</tg-emoji> Karta raqami: <code>{CARD_NUMBER}</code>\n\n<tg-emoji emoji-id='5465355447103332151'>📝</tg-emoji> Chekni rasm ko'rinishida yuboring.",
    )
    await state.set_state(ProStates.waiting_for_receipt)


@router.callback_query(
    StateFilter(ProStates.selecting_plan), lambda c: c.data == "pay_with_points"
)
async def pay_points(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    cost = data.get("point_cost")
    user = db.get_user(callback.from_user.id)

    if user and user[4] >= cost:
        db.add_global_score(callback.from_user.id, -cost)
        db.set_user_pro(callback.from_user.id)
        await callback.message.edit_text(
            "<tg-emoji emoji-id='5429402506639115783'>🎉</tg-emoji> <b>Tabriklaymiz!</b> Ballaringiz muvaffaqiyatli almashtirildi. Siz endi PRO foydalanuvchisiz!"
        )
        await state.clear()
    else:
        await callback.answer("❌ Ballaringiz yetarli emas!", show_alert=True)


@router.message(ProStates.waiting_for_receipt, lambda message: message.photo)
async def handle_receipt(message: types.Message, state: FSMContext):
    data = await state.get_data()
    plan = data.get("selected_plan")

    # Adminga yuborish
    await bot.send_photo(
        ADMIN_ID,
        message.photo[-1].file_id,
        caption=f"<tg-emoji emoji-id='5451690835162104526'>🔔</tg-emoji> <b>Yangi to'lov!</b>\n\n"
        f"👤 Foydalanuvchi: {message.from_user.full_name}\n"
        f"🆔 ID: <code>{message.from_user.id}</code>\n"
        f"📦 Tarif: {plan}\n\n"
        f"Tasdiqlash uchun: <code>/approve_pro {message.from_user.id}</code>",
    )
    await message.answer("✅ Chek adminga yuborildi. Tez orada tasdiqlanadi!")
    await state.clear()


@router.message(Command("approve_pro"), StateFilter("*"))
async def approve_pro(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        try:
            user_id = int(message.text.split(" ")[1])
            db.set_user_pro(user_id)
            await bot.send_message(
                user_id,
                "<tg-emoji emoji-id='5456434308057152829'>💎</tg-emoji> <b>Tabriklaymiz!</b> Sizning PRO obunangiz faollashtirildi!",
            )
            await message.answer(f"Foydalanuvchi {user_id} PRO qilindi.")
        except (IndexError, ValueError):
            await message.answer("Xato! Foydalanish: <code>/approve_pro USER_ID</code>")
    else:
        await message.answer("Siz admin emassiz!")


@router.message(lambda message: message.text == "⚙️ Admin Panel")
async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "⚙️ <b>Admin boshqaruv paneli</b>", reply_markup=get_admin_keyboard()
    )


@router.callback_query(lambda c: c.data == "admin_add_ad")
async def admin_add_ad_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📝 Reklama mazmunini yuboring (Matn, Rasm yoki Video):"
    )
    await state.set_state(AdminStates.waiting_for_ad_content)


@router.message(AdminStates.waiting_for_ad_content)
async def admin_save_ad(message: types.Message, state: FSMContext):
    if message.photo:
        db.add_ad("photo", message.photo[-1].file_id, message.caption)
    elif message.video:
        db.add_ad("video", message.video.file_id, message.caption)
    else:
        db.add_ad("text", message.text)

    await message.answer(
        "✅ Reklama bazaga qo'shildi!", reply_markup=get_admin_keyboard()
    )
    await state.clear()


@router.callback_query(lambda c: c.data == "admin_list_ads")
async def admin_list_ads(callback: types.CallbackQuery):
    ads = db.get_all_ads()
    if not ads:
        await callback.answer("Hozircha reklamalar yo'q", show_alert=True)
        return

    for ad in ads:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🗑 O'chirish", callback_data=f"admin_del_ad_{ad[0]}"
                    ),
                    InlineKeyboardButton(
                        text="✍️ Tahrirlash", callback_data=f"admin_edit_ad_{ad[0]}"
                    ),
                ]
            ]
        )
        text = f"Reklama #{ad[0]} ({ad[1]})"
        if ad[1] == "text":
            await callback.message.answer(f"{text}:\n\n{ad[2]}", reply_markup=kb)
        elif ad[1] == "photo":
            await callback.message.answer_photo(
                ad[2], caption=f"{text}\n{ad[3] or ''}", reply_markup=kb
            )
        elif ad[1] == "video":
            await callback.message.answer_video(
                ad[2], caption=f"{text}\n{ad[3] or ''}", reply_markup=kb
            )


@router.callback_query(lambda c: c.data.startswith("admin_del_ad_"))
async def admin_delete_ad(callback: types.CallbackQuery):
    ad_id = int(callback.data.split("_")[-1])
    db.delete_ad(ad_id)
    await callback.message.delete()
    await callback.answer("O'chirildi")


@router.callback_query(lambda c: c.data.startswith("admin_edit_ad_"))
async def admin_edit_ad_start(callback: types.CallbackQuery, state: FSMContext):
    ad_id = int(callback.data.split("_")[-1])
    await state.update_data(editing_ad_id=ad_id)
    await callback.message.answer("Yangi mazmunni yuboring:")
    await state.set_state(AdminStates.editing_ad_content)


@router.message(AdminStates.editing_ad_content)
async def admin_edit_ad_save(message: types.Message, state: FSMContext):
    data = await state.get_data()
    ad_id = data["editing_ad_id"]
    db.delete_ad(ad_id)  # Eskisini o'chirib yangisini qo'shamiz (sodda usul)
    if message.photo:
        db.add_ad("photo", message.photo[-1].file_id, message.caption)
    elif message.video:
        db.add_ad("video", message.video.file_id, message.caption)
    else:
        db.add_ad("text", message.text)
    await message.answer("✅ Tahrirlandi!")
    await state.clear()


@router.callback_query(lambda c: c.data == "admin_broadcast")
async def admin_broadcast_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Hamma foydalanuvchilarga yuboriladigan xabarni yuboring:"
    )
    await state.set_state(AdminStates.waiting_for_broadcast)


@router.message(AdminStates.waiting_for_broadcast)
async def admin_broadcast_send(message: types.Message, state: FSMContext):
    users = db.get_non_pro_users()  # Yoki hamma userlar funksiyasini qo'shish mumkin
    count = 0
    for u_id in users:
        try:
            await message.copy_to(u_id)
            count += 1
            await asyncio.sleep(0.1)
        except:
            pass
    await message.answer(f"✅ {count} kishiga yuborildi.")
    await state.clear()


@router.message(StateFilter("*"), lambda message: message.text == "🎮 O'yin boshlash")
async def start_game_setup(message: types.Message, state: FSMContext):
    """O'yin sozlash bosqichi"""
    await state.clear()
    await message.answer(
        "<tg-emoji emoji-id='5931778537936657593'>🎮</tg-emoji> <b>O'yin rejimi:</b>\n\n"
        "1. Dost bilan oynash - Do'stlaringizni taklif qilishingiz mumkin\n"
        "2. Yolg'iz oynash - O'z bilimingizni sinash",
        reply_markup=get_modes_keyboard(),
    )
    await state.set_state(GameStates.selecting_mode)


@router.callback_query(lambda c: c.data.startswith("mode_"))
async def process_mode(callback: types.CallbackQuery, state: FSMContext):
    mode = callback.data.replace("mode_", "")
    await state.update_data(game_mode=mode)
    await callback.message.edit_text(
        "📚 <b>Fanni tanlang:</b>",
        reply_markup=get_subjects_keyboard(),
    )
    await state.set_state(GameStates.selecting_subject)


@router.callback_query(lambda c: c.data.startswith("subject_"))
async def process_subject(callback: types.CallbackQuery, state: FSMContext):
    """Fan tanlash"""
    subject = callback.data.replace("subject_", "")
    subject_names = {
        "matematika": "📐 Matematika",
        "ona_tili": "📝 Ona tili",
        "tarix": "📜 Tarix",
        "ingliz_tili": "🇬🇧 Ingliz tili",
        "boshqa": "🌍 Boshqa fanlar",
    }

    await state.update_data(subject=subject)

    await callback.message.edit_text(
        f"<tg-emoji emoji-id='5877465816030515018'>📚</tg-emoji> Siz <b>{subject_names.get(subject, subject)}</b>ni tanladingiz!\n\n"
        "Endi qiyinlik darajasini tanlang:",
        reply_markup=get_difficulty_keyboard(),
    )
    await callback.answer()
    await state.set_state(GameStates.selecting_difficulty)


@router.callback_query(lambda c: c.data.startswith("difficulty_"))
async def process_difficulty(callback: types.CallbackQuery, state: FSMContext):
    """Qiyinlik tanlash"""
    difficulty = callback.data.replace("difficulty_", "")
    difficulty_names = {"oson": "🟢 Oson", "ortacha": "🟡 Ortacha", "qiyin": "🔴 Qiyin"}

    data = await state.get_data()
    subject = data.get("subject")
    mode = data.get("game_mode")

    # O'yin yaratish
    user_id = callback.from_user.id
    username = callback.from_user.username or callback.from_user.first_name

    game_id, game_code = db.create_game(user_id, subject, difficulty)

    # Yaratuvchini o'yinchilar ro'yxatiga qo'shish
    db.add_player(game_id, user_id, username)

    # User game ni saqlash
    user_games[user_id] = game_id

    subject_names = {
        "matematika": "📐 Matematika",
        "ona_tili": "📝 Ona tili",
        "tarix": "📜 Tarix",
        "ingliz_tili": "🇬🇧 Ingliz tili",
        "boshqa": "🌍 Boshqa fanlar",
    }

    if mode == "solo":
        # Solo rejimda o'yinni darhol boshlash
        questions = db.get_questions_by_subject(subject, 10)
        game_questions[game_id] = questions
        db.update_game_status(game_id, "playing")

        await callback.message.edit_text(
            f"🚀 <b>Yolg'iz o'yin boshlanmoqda!</b>\n"
            f"Fan: {subject_names.get(subject, subject)}\n"
            f"Tayyor turing..."
        )
        await asyncio.sleep(1)
        await send_question(user_id, game_id, 1, questions)
        await state.set_state(GameStates.answering)
        return

    # Link yaratish
    bot_info = await bot.get_me()
    invite_link = f"https://t.me/{bot_info.username}?start={game_code}"

    await callback.message.edit_text(
        f"<tg-emoji emoji-id='5456434308057152829'>✅</tg-emoji> <b>O'yin yaratildi!</b>\n\n"
        f"📌 Kod: {game_code}\n"
        f"📚 Fan: {subject_names.get(subject, subject)}\n"
        f"📊 Qiyinlik: {difficulty_names.get(difficulty, difficulty)}\n\n"
        f"🔗 Do'stingiz uchun link:\n{invite_link}\n\n"
        f"📝 Do'stingiz linkga qo'shilganda, sizga xabar keladi.\n"
        f"➕ Yana odam qo'shish uchun linkni boshqalarga yuboring.\n\n"
        f"🎯 O'yinni boshlash uchun pastdagi tugmani bosing:",
        reply_markup=get_start_game_keyboard(game_code),
    )
    await callback.answer()
    await state.set_state(GameStates.waiting_for_start)


@router.callback_query(lambda c: c.data.startswith("start_game_"))
async def start_game(callback: types.CallbackQuery, state: FSMContext):
    """O'yinni boshlash"""
    game_code = callback.data.replace("start_game_", "")
    game = db.get_game_by_code(game_code)

    if not game:
        await callback.message.edit_text("❌ O'yin topilmadi!")
        await callback.answer()
        return

    game_id = game[0]
    subject = game[3]

    # Savollarni olish
    questions = db.get_questions_by_subject(subject, 10)
    game_questions[game_id] = questions

    # O'yin holatini boshlash
    db.update_game_status(game_id, "playing")

    # Barcha o'yinchilarni olish va ularning har biriga birinchi savolni yuborish
    players = db.get_players(game_id)
    for player in players:
        player_id = player[2]  # players jadvalidagi user_id ustuni
        await send_question(player_id, game_id, 1, questions)

    await callback.answer()
    await state.set_state(GameStates.answering)


async def send_question(user_id, game_id, question_num, questions):
    """Savolni aniq bir foydalanuvchiga yuborish"""
    if question_num > len(questions):
        # O'yin tugadi
        await end_game(user_id, game_id)
        return

    # Reklama mantiqi: 1-savolda, PRO emas va bugun ko'rmagan bo'lsa
    if question_num == 1:
        user = db.get_user(user_id)
        today = datetime.now().strftime("%Y-%m-%d")
        if user and user[5] == 0 and user[6] != today:
            ad = db.get_random_ad()
            if ad:
                try:
                    if ad[1] == "text":
                        await bot.send_message(user_id, f"📢 <b>REKLAMA</b>\n\n{ad[2]}")
                    elif ad[1] == "photo":
                        await bot.send_photo(
                            user_id,
                            ad[2],
                            caption=f"📢 <b>REKLAMA</b>\n\n{ad[3] or ''}",
                        )
                    elif ad[1] == "video":
                        await bot.send_video(
                            user_id,
                            ad[2],
                            caption=f"📢 <b>REKLAMA</b>\n\n{ad[3] or ''}",
                        )

                    db.update_user_ad_time(user_id, today)
                    await asyncio.sleep(2)  # Reklamani ko'rib olish uchun kichik pauza
                except:
                    pass

    q = questions[question_num - 1]
    question_id = q[0]
    question_text = q[2]
    option_a = q[3]
    option_b = q[4]
    option_c = q[5]
    option_d = q[6]

    # Variantlarni ro'yxatga olish va aralashtirish
    options = [(option_a, "A"), (option_b, "B"), (option_c, "C"), (option_d, "D")]
    random.shuffle(options)

    keyboard = []
    row = []
    for i, (text, code) in enumerate(options):
        row.append(
            InlineKeyboardButton(
                text=text, callback_data=f"a_{game_id}_{question_num}_{code}"
            )
        )
        if len(row) == 2:
            keyboard.append(row)
            row = []

    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

    await bot.send_message(
        chat_id=user_id,
        text=f"<tg-emoji emoji-id='5931778537936657593'>📝</tg-emoji> <b>Savol {question_num}/10</b>\n\n{question_text}",
        reply_markup=markup,
    )


@router.callback_query(lambda c: c.data.startswith("a_"))
async def process_answer(callback: types.CallbackQuery, state: FSMContext):
    """Javobni qayta ishlash"""
    parts = callback.data.split("_")
    game_id = int(parts[1])
    question_num = int(parts[2])
    answer = parts[3]
    user_id = callback.from_user.id
    username = callback.from_user.username or callback.from_user.first_name

    # Javobni saqlash
    if game_id not in game_answers:
        game_answers[game_id] = {}

    if question_num not in game_answers[game_id]:
        game_answers[game_id][question_num] = {}

    game_answers[game_id][question_num][user_id] = answer

    # To'g'ri javobni tekshirish
    questions = game_questions.get(game_id, [])
    if question_num <= len(questions):
        q = questions[question_num - 1]
        correct = q[7]

        if answer == correct:
            # Ball qo'shish
            current_score = db.get_player_score(game_id, user_id)
            db.update_score(game_id, user_id, current_score + 5)
            await callback.answer("✅ To'g'ri!", show_alert=True)
        else:
            await callback.answer(
                f"❌ Noto'g'ri! To'g'ri javob: {correct}", show_alert=True
            )

    # Keyingi savolga o'tish
    if question_num < 10:
        await send_question(user_id, game_id, question_num + 1, questions)
    else:
        await end_game(user_id, game_id)

    await callback.answer()


async def end_game(user_id, game_id):
    """O'yin tugashi va natijalarni foydalanuvchiga yuborish"""
    players = db.get_players(game_id)

    # O'yinni tugatgan o'yinchining ma'lumotlarini topish
    current_player = next((p for p in players if p[2] == user_id), None)
    if not current_player:
        return

    # Faqat shu foydalanuvchi uchun ballni bir marta qo'shish va saqlash
    player_score = current_player[4]
    db.add_global_score(user_id, player_score)
    db.save_result(game_id, user_id, current_player[3], player_score, 10)

    # Umumiy natijalarni ko'rsatish
    results_text = f"<tg-emoji emoji-id='5280769763398671636'>🏆</tg-emoji> <b>O'YIN YAKUNLANDI</b>\n\nSizning natijangiz: <b>{player_score} ball</b>\n\nBarcha o'yinchilar:\n"
    for i, p in enumerate(sorted(players, key=lambda x: x[4], reverse=True), 1):
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        results_text += f"{medal} {p[3]}: {p[4]} ball\n"

    try:
        await bot.send_message(
            user_id,
            results_text + "\nSizning ballaringiz global hisobga qo'shildi!",
            reply_markup=get_main_menu(user_id),
        )
    except:
        pass


# Asosiy funksiya
async def main():
    # Database ni ishga tushirish
    db.init_db()

    # Router ni qo'shish
    dp.include_router(router)

    # Botni ishga tushirish
    print("\n" + "=" * 30)
    print("🚀 Bot muvaffaqiyatli ishga tushdi!")
    print("🤖 @ingiz_bot_username")
    print("=" * 30 + "\n")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
