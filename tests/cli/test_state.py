from pathlib import Path
from types import SimpleNamespace

import pytest
from pytest_mock import MockerFixture

from tiddl.cli import state
from tiddl.core.api import AuthService, MemoryAuthStore
from tiddl.core.exceptions import CLIValidationException
from tiddl.core.models.credentials import AuthData
from tiddl.core.tiddl import Tiddl


@pytest.fixture(autouse=True)
def reset_state(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(state, "_tiddl", None)


def test_get_tiddl_before_init_fails():
    with pytest.raises(RuntimeError, match="init_tiddl"):
        state.get_tiddl()


def test_init_tiddl_uses_app_dir_and_options(mocker: MockerFixture, tmp_path: Path):
    mocker.patch.object(state, "APP_PATH", tmp_path)

    tiddl = state.init_tiddl(omit_cache=True, debug=True)

    assert state.get_tiddl() is tiddl
    assert isinstance(tiddl, Tiddl)
    assert tiddl.config is state.CONFIG
    assert tiddl._cache_path == tmp_path / "api_cache"
    assert tiddl._debug_path == tmp_path / "api_debug"
    assert tiddl._omit_cache is True


def test_logged_in_tiddl_requires_login(monkeypatch: pytest.MonkeyPatch):
    service = AuthService(MemoryAuthStore(AuthData(token="t")))
    monkeypatch.setattr(state, "_tiddl", SimpleNamespace(auth=service))

    with pytest.raises(CLIValidationException, match="tiddl auth login"):
        state.get_authenticated_tiddl()


def test_logged_in_tiddl_returns_instance(monkeypatch: pytest.MonkeyPatch):
    data = AuthData(
        token="t", refresh_token="r", user_id="1", country_code="US", expires_at=0
    )
    fake = SimpleNamespace(auth=AuthService(MemoryAuthStore(data)))
    monkeypatch.setattr(state, "_tiddl", fake)

    assert state.get_authenticated_tiddl() is fake
