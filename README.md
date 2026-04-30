# 🎮 Quiz Bot

Telegram bot orqali fanlar bo'yicha testlar va musobaqalar o'tkazish uchun mo'ljallangan loyiha.

## Funksiyalar

- **O'yin yaratish** - Fan va qiyinlik darajasini tanlash
- **Do'stlarni taklif qilish** - Maxsus havola (link) orqali o'yinga qo'shish
- **Jonli test** - Barcha o'yinchilar bir vaqtda savollarga javob beradi
- **Reyting** - O'yin yakunida g'oliblarni aniqlash

## O'rnatish

1. Python 3.8+ o'rnatilgan bo'lishi kerak
2. Kerakli paketlarni o'rnatish:

```bash
pip install aiogram
```

3. `config.py` faylida `API_TOKEN` ni o'zgartiring:

```python
API_TOKEN = "YOUR_BOT_TOKEN_HERE"
```

4. Botni ishga tushirish:

```bash
python main.py
```

## Foydalanish

1. Botga `/start` yuboring
2. **🎮 O'yin boshlash** tugmasini bosing.
3. Fan (Matematika, Ona tili, Tarix, Ingliz tili) va qiyinlik darajasini tanlang.
4. Bot bergan linkni do'stingizga yuboring va ular qo'shilgach "O'yinni boshlash" tugmasini bosing.

## Botni yaratish

1. @BotFather ga boring
2. `/newbot` buyrug'ini yuboring
3. Bot nomi va username kiriting
4. Olgan tokenni `config.py` ga yozing

## Muhim

- Botni ishga tushirishdan oldin `config.py` dagi TOKEN ni o'zgartiring!
- Kanal ID si `-100` bilan boshlanadi (masalan: -1001234567890)
