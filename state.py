"""Состояние пользователей (хранится в state.json)."""
import json

from config import NONE, STATE_FILE

users: dict[str, dict] = json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}
busy: set[int] = set()          # пользователи с активной генерацией
last_job: dict[int, dict] = {}  # последняя генерация для кнопок «ещё раз»/PNG


def u(uid: int) -> dict:
    return users.setdefault(str(uid), {"adult": False, "lora": NONE, "size": 0})


def save() -> None:
    STATE_FILE.write_text(json.dumps(users))
