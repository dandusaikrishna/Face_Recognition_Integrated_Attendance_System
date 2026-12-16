import hashlib
import hmac
import json
import os
import tempfile
from pathlib import Path


class PasswordStore:
    """Salted PBKDF2 password storage for the local application."""

    ITERATIONS = 200_000

    def __init__(self, path: Path, legacy_path: Path | None = None):
        self.path = path
        self.legacy_path = legacy_path

    @classmethod
    def _hash(cls, password: str, salt: bytes) -> str:
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, cls.ITERATIONS
        ).hex()

    def set(self, password: str) -> None:
        salt = os.urandom(16)
        payload = json.dumps(
            {"salt": salt.hex(), "hash": self._hash(password, salt)}
        )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=f".{self.path.name}.",
                delete=False,
            ) as file:
                temporary_path = Path(file.name)
                file.write(payload)
            os.replace(temporary_path, self.path)
        finally:
            if temporary_path is not None and temporary_path.exists():
                temporary_path.unlink()

    def check(self, password: str) -> bool:
        if self.path.exists():
            return self._check_json(password)
        if self.legacy_path is not None and self.legacy_path.exists():
            try:
                return hmac.compare_digest(
                    self.legacy_path.read_text(encoding="utf-8").strip(),
                    password,
                )
            except (OSError, UnicodeError):
                return False
        return False

    def _check_json(self, password: str) -> bool:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            salt = bytes.fromhex(data["salt"])
            stored_hash = data["hash"]
            if not isinstance(stored_hash, str):
                return False
            return hmac.compare_digest(self._hash(password, salt), stored_hash)
        except (
            OSError,
            UnicodeError,
            json.JSONDecodeError,
            KeyError,
            TypeError,
            ValueError,
        ):
            return False
