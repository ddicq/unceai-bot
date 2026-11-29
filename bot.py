"""UnceAI | Uncensored AI — Telegram-бот. Запуск: python bot.py"""
import asyncio
import html
import logging
import os
import tempfile
import time

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import BotCommand, CallbackQuery, FSInputFile, Message

import texts
from config import (BOT_NAME, BOT_TOKEN, GENERATION_TIMEOUT, LORA_NAMES, LORAS,
                    PROGRESS_STEP, EXAMPLES)
from filters import check_request
from generator import get_client, run_generation
from keyboards import (MENU_BTNS, adult_kb, examples_kb, reply_menu, result_kb,
                       settings_kb)
from state import busy, last_job, save, u

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("unceai")
dp = Dispatcher()


# ---------- Старт и возраст ----------
@dp.message(CommandStart())
async def start(m: Message):
    if u(m.from_user.id)["adult"]:
        return await m.answer(texts.WELCOME, parse_mode="HTML", reply_markup=reply_menu())
    await m.answer(texts.WELCOME + texts.AGE_CONFIRM, parse_mode="HTML", reply_markup=adult_kb())


@dp.callback_query(F.data == "adult")
async def adult(c: CallbackQuery):
    u(c.from_user.id)["adult"] = True
    save()
    await c.message.edit_text(texts.ACCESS_OPEN, parse_mode="HTML")
    await c.message.answer("Меню внизу ⬇️", reply_markup=reply_menu())
    await c.answer("Добро пожаловать 🔥")


# ---------- Справка, примеры, настройки ----------
@dp.message(Command("help"))
async def help_cmd(m: Message):
    await m.answer(texts.HELP, parse_mode="HTML")


@dp.message(Command("examples"))
async def examples_cmd(m: Message):
    await m.answer(texts.EXAMPLES_TITLE, parse_mode="HTML", reply_markup=examples_kb())


@dp.callback_query(F.data.startswith("ex:"))
async def example_run(c: CallbackQuery, bot: Bot):
    await c.answer()
    await process(c.message, EXAMPLES[int(c.data[3:])], None, bot, c.from_user.id)


@dp.message(Command("settings"))
async def settings(m: Message):
    await m.answer(texts.settings_text(m.from_user.id), parse_mode="HTML",
                   reply_markup=settings_kb(m.from_user.id))


@dp.callback_query(F.data.startswith(("lora:", "size:")))
async def set_opt(c: CallbackQuery):
    kind, idx = c.data.split(":")
    s = u(c.from_user.id)
    s["lora" if kind == "lora" else "size"] = LORA_NAMES[int(idx)] if kind == "lora" else int(idx)
    save()
    await c.message.edit_text(texts.settings_text(c.from_user.id), parse_mode="HTML",
                              reply_markup=settings_kb(c.from_user.id))
    await c.answer("Сохранено ✅")


@dp.message(F.text.in_(MENU_BTNS))
async def menu_buttons(m: Message):
    act = MENU_BTNS[m.text]
    if act == "create":
        await m.answer(texts.CREATE_HINT, parse_mode="HTML")
    elif act == "settings":
        await settings(m)
    elif act == "examples":
        await examples_cmd(m)
    else:
        await help_cmd(m)


# ---------- Генерация ----------
async def animate(status: Message, t0: float):
    step = 0
    try:
        while True:
            await asyncio.sleep(PROGRESS_STEP)
            step = min(step + 1, len(texts.BAR) - 1)
            await status.edit_text(texts.progress_text(step, time.time() - t0), parse_mode="HTML")
    except Exception:
        pass


async def process(m: Message, prompt: str, img_path: str | None, bot: Bot, uid: int):
    s = u(uid)
    lora = s["lora"]
    if not s["adult"]:
        return await m.answer("Сначала подтверди возраст: /start")
    if LORAS[lora][1] and not img_path:
        return await m.answer(f"LoRA «{lora}» работает с фото. Пришли картинку с подписью-описанием.")
    refusal = check_request(prompt, lora, has_image=bool(img_path))
    if refusal:
        return await m.answer(refusal, parse_mode="HTML")
    if uid in busy:
        return await m.answer("⏳ Предыдущая генерация ещё идёт.")

    busy.add(uid)
    status = await m.answer(texts.progress_text(0), parse_mode="HTML")
    t0 = time.time()
    anim = asyncio.create_task(animate(status, t0))
    try:
        client = await get_client()
        path = await asyncio.wait_for(
            asyncio.to_thread(run_generation, client, prompt, img_path, lora, s["size"]),
            GENERATION_TIMEOUT)
        last_job[uid] = {"prompt": prompt, "img": img_path, "path": path}
        await m.answer_photo(FSInputFile(path),
                             caption=texts.caption(time.time() - t0, lora, s["size"], prompt),
                             parse_mode="HTML", reply_markup=result_kb())
    except asyncio.TimeoutError:
        await m.answer("⌛ Space не ответил вовремя. Попробуй позже.")
    except Exception as e:
        log.exception("generation failed")
        text = str(e)
        if "quota" in text.lower() or "zerogpu" in text.lower():
            text = "Исчерпан лимит ZeroGPU. Подожди или используй HF_TOKEN с PRO."
        await m.answer(f"❌ Ошибка: {html.escape(text[:300])}", parse_mode="HTML")
    finally:
        busy.discard(uid)
        anim.cancel()
        await status.delete()


@dp.callback_query(F.data.in_({"again", "png"}))
async def actions(c: CallbackQuery, bot: Bot):
    job = last_job.get(c.from_user.id)
    if not job:
        return await c.answer("Нет данных, сгенерируй заново", show_alert=True)
    await c.answer()
    if c.data == "png":
        return await c.message.answer_document(FSInputFile(job["path"]))
    await process(c.message, job["prompt"], job["img"], bot, c.from_user.id)


@dp.message(F.photo)
async def on_photo(m: Message, bot: Bot):
    prompt = (m.caption or "").strip()
    if not prompt:
        return await m.answer("Добавь подпись к фото — что нужно изменить.")
    path = os.path.join(tempfile.mkdtemp(prefix="unceai_"), "in.jpg")
    await bot.download(m.photo[-1], destination=path)
    await process(m, prompt, path, bot, m.from_user.id)


@dp.message(F.text & ~F.text.startswith("/"))
async def on_text(m: Message, bot: Bot):
    await process(m, m.text.strip()[:4000], None, bot, m.from_user.id)


# ---------- Запуск ----------
async def main():
    bot = Bot(BOT_TOKEN)
    await bot.set_my_name(BOT_NAME)
    await bot.set_my_commands([
        BotCommand(command="start", description="🔥 Запустить бота"),
        BotCommand(command="settings", description="⚙️ Стиль и формат"),
        BotCommand(command="examples", description="💡 Примеры промптов"),
        BotCommand(command="help", description="ℹ️ Как пользоваться"),
    ])
    await bot.set_my_short_description("🔥 Нейро-студия без цензуры: фото, арты, редактирование. 18+")
    await bot.set_my_description(
        "UnceAI | Uncensored AI — генерируй фото и арты без цензуры и фильтров. "
        "Текст → картинка, редактирование фото, десятки стилей. Только 18+.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
