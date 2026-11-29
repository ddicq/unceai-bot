"""Фильтры безопасности. Блокируют контент с несовершеннолетними
и NSFW-редактирование загруженных фото реальных людей."""
import re

from config import LORAS

MINOR = re.compile(
    
)
SEXUAL = re.compile(
  
)

REFUSE_MINORS = "🚫 <b>Отказ.</b> Контент с участием несовершеннолетних не генерируется."
REFUSE_PHOTO_NSFW = "🚫 NSFW-стили недоступны при редактировании загруженных фото."


def check_request(prompt: str, lora: str, has_image: bool) -> str | None:
    """Возвращает текст отказа или None, если запрос разрешён."""
    is_nsfw_lora = LORAS[lora][2]
    if MINOR.search(prompt) and (SEXUAL.search(prompt) or is_nsfw_lora):
        return REFUSE_MINORS
    if has_image and is_nsfw_lora:
        return REFUSE_PHOTO_NSFW
    return None
