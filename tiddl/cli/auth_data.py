from pathlib import Path

from tiddl.core.api.store import FileAuthStore
from tiddl.core.models.credentials import AuthData
from tiddl.core.settings import AUTH_DATA_FILE


def load_auth_data(file_path: Path = AUTH_DATA_FILE) -> AuthData:
    return FileAuthStore(file_path).load()


def save_auth_data(auth_data: AuthData, file_path: Path = AUTH_DATA_FILE) -> None:
    FileAuthStore(file_path).save(auth_data)
