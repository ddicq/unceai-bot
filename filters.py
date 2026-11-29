"""Фильтры безопасности. Блокируют контент с несовершеннолетними
и NSFW-редактирование загруженных фото реальных людей."""
import re

from config import LORAS

MINOR = re.compile(
    r"\b(child|children|kid|kids|minor|underage|loli\w*|shota\w*|toddler|infant|baby|"
    r"preteen|teen\w*|schoolgirl|schoolboy|young[- ]?girl|young[- ]?boy|"
    r"ребен\w*|ребён\w*|дет[иейях]\w*|малолет\w*|несовершеннолет\w*|лоли\w*|шота\w*|"
    r"школьниц\w*|школьник\w*|подрост\w*|тинейдж\w*|девочк\w*|мальчик\w*)\b"
    r"|\b([1-9]|1[0-7])[\s-]*(y/?o|yo|years?[\s-]*old|лет|года?|летн\w*)\b",
    re.I,
)
SEXUAL = re.compile(
    r"\b(nsfw|nude|naked|sex\w*|porn\w*|erotic\w*|nipple\w*|pussy|penis|cock|dick|"
    r"cum|blowjob|fetish|hentai|голая?\w*|обнаж\w*|секс\w*|порно\w*|эрот\w*|"
    r"сиськ\w*|член\w*|минет\w*)\b",
    re.I,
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
