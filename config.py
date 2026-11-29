"""Конфигурация бота: токены, модель, LoRA, форматы, примеры."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ---------- Секреты (.env) ----------
BOT_TOKEN = os.environ["BOT_TOKEN"]
HF_TOKEN = os.getenv("HF_TOKEN") or None
SPACE_ID = os.getenv("SPACE_ID", "Guaryn/qwen-image-2.1-uncensored-aio-loras")

# ---------- Бот ----------
BOT_NAME = "UnceAI | Uncensored AI"
STATE_FILE = Path("state.json")
GENERATION_TIMEOUT = 420          # сек
PROGRESS_STEP = 4                 # как часто обновлять прогресс-бар, сек

# ---------- Модель (из app.py Space) ----------
NONE = "None (Base Uncensored)"
# имя LoRA: (шаги по умолчанию, нужно ли фото, nsfw)
LORAS = {
    NONE: (30, False, False),
    "Anime Consistency": (28, False, False),
    "Quality Fix": (28, False, False),
    "Viggle Turbo (6-Step)": (6, False, False),
    "NSFW (general)": (28, False, True),
    "NSFW male (CoachBate preview)": (28, False, True),
    "Natural Exposure": (30, True, False),
    "Photoreal Characters": (30, True, False),
    "Edit Consistency": (25, True, False),
    "Outpaint": (25, True, False),
}
LORA_NAMES = list(LORAS)

SIZES = [
    "Square · 1:1 (1024x1024)",
    "Landscape · 16:9 (1344x768)",
    "Portrait · 9:16 (768x1344)",
    "Landscape · 4:3 (1152x864)",
    "Portrait · 3:4 (864x1152)",
]

EXAMPLES = [
    "Киберпанк-самурай в дождливом Токио, неоновый свет, светящаяся катана, туман",
    "Реалистичный портрет девушки с рыжими волосами, золотой час, 85mm, мягкий боке",
    "Милый стимпанк-робот держит стеклянный цветок, латунные шестерёнки, детально",
    "Горное озеро осенью на рассвете, отражение сосен, эпичное небо, 8k",
]
