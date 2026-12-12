import base64
import json
from pathlib import Path
from typing import Any

from lib.react import Source

SAVE_FILE = Path("save.dat")
SECRET_KEY = b"Roughlite_Super_Secret_Key_2026"

def _xor_cipher(data: bytes, key: bytes) -> bytes:
    key_len = len(key)
    return bytes(b ^ key[i % key_len] for i, b in enumerate(data))

class Player:
    def __init__(self) -> None:
        raw = self._load_from_disk()

        # Единственное место, где объявляются статы и их дефолтные значения
        self.coins: Source[int] = Source(int(raw.get("coins", 0)))
        self.hp: Source[int] = Source(int(raw.get("hp", 100)))
        self.armor: Source[int] = Source(int(raw.get("armor", 0)))
        self.has_lantern: Source[bool] = Source(bool(raw.get("has_lantern", False)))

        # Автоматическая подписка всех Source на сохранение
        for attr in self._sources().values():
            attr.changed.connect(lambda *_: self.save())

    def _sources(self) -> dict[str, Source[Any]]:
        """Собирает все поля-источники объекта для сериализации и подписок."""
        return {
            name: val
            for name, val in vars(self).items()
            if isinstance(val, Source)
        }

    def _load_from_disk(self) -> dict[str, Any]:
        if not SAVE_FILE.exists():
            return {}
        try:
            encoded_bytes = SAVE_FILE.read_bytes()
            encrypted_bytes = base64.b64decode(encoded_bytes)
            json_bytes = _xor_cipher(encrypted_bytes, SECRET_KEY)
            data = json.loads(json_bytes.decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def save(self) -> None:
        payload = {name: src.get() for name, src in self._sources().items()}
        json_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        encrypted_bytes = _xor_cipher(json_bytes, SECRET_KEY)
        SAVE_FILE.write_bytes(base64.b64encode(encrypted_bytes))

player = Player()