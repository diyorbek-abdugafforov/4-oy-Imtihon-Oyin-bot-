from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def asosiy_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="➕ O'yin qo'shish", style="primary"),
                KeyboardButton(text="🗑️ O'yin o'chirish", style="danger")
            ],
            [
                KeyboardButton(text="📃 O'yinlar ro'yxati", style="primary"),
                KeyboardButton(text="🔎 Qidiruv", style="success")
            ]
        ],
        resize_keyboard=True
    )

def bekor_qilish_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🚫 Bekor qilish")]
        ],
        resize_keyboard=True
    )

