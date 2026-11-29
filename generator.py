"""Клиент HF Space: отправка запроса на генерацию."""
import asyncio

from gradio_client import Client, handle_file

from config import HF_TOKEN, LORAS, SIZES, SPACE_ID

_client: Client | None = None
_lock = asyncio.Lock()


async def get_client() -> Client:
    global _client
    async with _lock:
        if _client is None:
            _client = await asyncio.to_thread(Client, SPACE_ID, token=HF_TOKEN)
        return _client


def run_generation(client: Client, prompt: str, img_path: str | None, lora: str, size_idx: int) -> str:
    """Блокирующий вызов — запускать через asyncio.to_thread. Возвращает путь к PNG."""
    mode = "Edit Image (1 Ref)" if img_path else "Text to Image"
    result = client.predict(
        prompt, mode,
        handle_file(img_path) if img_path else None,
        None,                        # ref_image_2
        lora, 1.0, "", "",           # lora, strength, custom repo/file
        SIZES[size_idx], LORAS[lora][0],
        42, True,                    # seed, randomize
        api_name="/generate",
    )
    return result[0]
