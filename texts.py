"""Тексты и оформление сообщений."""
import html

from config import BOT_NAME, SIZES
from state import u

LINE = "━━━━━━━━━━━━━━━━"
BAR = ["▱▱▱▱▱▱▱▱", "▰▱▱▱▱▱▱▱", "▰▰▱▱▱▱▱▱", "▰▰▰▱▱▱▱▱", "▰▰▰▰▱▱▱▱",
       "▰▰▰▰▰▱▱▱", "▰▰▰▰▰▰▱▱", "▰▰▰▰▰▰▰▱"]

WELCOME = (
    f"🔥 <b>UnceAI</b> <i>| Uncensored AI</i>\n{LINE}\n\n"
    "Твоя личная нейро-студия прямо в Telegram.\n"
    "<b>Без цензуры. Без фильтров. Без ограничений фантазии.</b>\n\n"
    "📸 <b>Фото и арты</b> — реалистичные фото, аниме, 3D, концепт-арт\n"
    "🖼 <b>Редактирование</b> — пришли фото и опиши, что изменить\n"
    "🎭 <b>Стили LoRA</b> — аниме, фотореализм, NSFW, апскейл, outpaint\n"
    "📐 <b>Любой формат</b> — квадрат, 16:9, 9:16, 4:3, 3:4\n"
    "🔞 <b>Взрослый контент</b> разрешён — модель ничего не режет\n\n"
    f"{LINE}\n"
    "✍️ <b>Просто напиши, что хочешь увидеть</b> — и я нарисую."
)

AGE_CONFIRM = "\n\n👇 <b>Подтверди возраст, чтобы начать:</b>"
ACCESS_OPEN = "✅ <b>Доступ открыт!</b>\nНапиши, что нарисовать 👇"

HELP = (
    f"💡 <b>Как пользоваться</b>\n{LINE}\n\n"
    "1️⃣ <b>Текст → картинка</b>\nНапиши описание: <code>киберпанк-самурай под дождём, неон</code>\n\n"
    "2️⃣ <b>Редактирование</b>\nПришли фото <b>с подписью</b>, что изменить\n\n"
    "3️⃣ <b>Стиль</b>\n/settings → выбери LoRA и формат кадра\n\n"
    "💎 <b>Совет:</b> пиши подробно — свет, ракурс, стиль, детали. "
    "Английский даёт чуть лучший результат, но русский тоже работает."
)

EXAMPLES_TITLE = f"💡 <b>Примеры</b>\n{LINE}\nНажми — и я сразу нарисую:"
CREATE_HINT = "✍️ <b>Напиши описание</b> — или пришли фото с подписью для редактирования."


def settings_text(uid: int) -> str:
    s = u(uid)
    return (f"⚙️ <b>Настройки</b>\n{LINE}\n"
            f"🎭 Стиль: <b>{html.escape(s['lora'].split(' (')[0])}</b>\n"
            f"📐 Формат: <b>{html.escape(SIZES[s['size']].split(' (')[0])}</b>\n\n"
            "<i>🖼 — стили для редактирования: присылай фото с подписью</i>")


def progress_text(step: int, elapsed: float | None = None) -> str:
    tail = f"прошло {elapsed:.0f} сек" if elapsed is not None else "обычно 20–90 сек"
    return f"🎨 <b>Рисую…</b>\n{BAR[step]}\n<i>{tail}</i>"


def caption(elapsed: float, lora: str, size_idx: int, prompt: str) -> str:
    return (f"✨ <b>Готово!</b> · {elapsed:.0f} сек\n{LINE}\n"
            f"🎭 {html.escape(lora.split(' (')[0])}  ·  📐 {html.escape(SIZES[size_idx].split(' (')[0])}\n"
            f"💬 <i>{html.escape(prompt[:180])}</i>\n\n🔥 <b>UnceAI</b> | Uncensored AI")
