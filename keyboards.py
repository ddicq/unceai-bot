"""Клавиатуры бота."""
from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup,
                           KeyboardButton, ReplyKeyboardMarkup)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import EXAMPLES, LORA_NAMES, LORAS, SIZES
from state import u

MENU_BTNS = {"🎨 Создать": "create", "⚙️ Настройки": "settings",
             "💡 Примеры": "examples", "ℹ️ Помощь": "help"}


def reply_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🎨 Создать"), KeyboardButton(text="⚙️ Настройки")],
                  [KeyboardButton(text="💡 Примеры"), KeyboardButton(text="ℹ️ Помощь")]],
        resize_keyboard=True, input_field_placeholder="Опиши, что нарисовать…")


def adult_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Мне есть 18 — войти", callback_data="adult")]])


def result_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🔁 Ещё вариант", callback_data="again"),
        InlineKeyboardButton(text="📎 PNG без сжатия", callback_data="png")]])


def examples_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for i, t in enumerate(EXAMPLES):
        b.button(text="🎲 " + (t[:34] + "…"), callback_data=f"ex:{i}")
    b.adjust(1)
    return b.as_markup()


def settings_kb(uid: int) -> InlineKeyboardMarkup:
    s = u(uid)
    b = InlineKeyboardBuilder()
    for i, name in enumerate(LORA_NAMES):
        mark = "🟢 " if name == s["lora"] else "⚪️ "
        label = ("🖼 " if LORAS[name][1] else "") + name.replace(" (Base Uncensored)", " · база").split(" (")[0]
        b.button(text=mark + label, callback_data=f"lora:{i}")
    b.adjust(1)
    sizes = InlineKeyboardBuilder()
    for i, name in enumerate(SIZES):
        sizes.button(text=("🟢 " if i == s["size"] else "") + name.split(" (")[0], callback_data=f"size:{i}")
    sizes.adjust(2)
    b.attach(sizes)
    return b.as_markup()
