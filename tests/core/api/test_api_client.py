import json
from pathlib import Path

import pytest
from pydantic import BaseModel
from pytest_mock import MockerFixture

from tiddl.core.api.client import TidalClient
from tiddl.core.exceptions import ApiError


def test_tidal_client_init(mocker: MockerFixture):
    mock_cached_session = mocker.patch("tiddl.core.api.client.CachedSession")
    mock_session = mock_cached_session.return_value

    client = TidalClient(
        token="test-token",
        cache_name="test_cache",
        omit_cache=True,
        debug_path=Path("/tmp/debug"),
    )

    mock_cached_session.assert_called_once_with(
        cache_name="test_cache", always_revalidate=True
    )

    assert client.token == "test-token"
    assert client.debug_path == Path("/tmp/debug")
    assert client.session is mock_session
    assert mock_session.headers["Authorization"] == "Bearer test-token"
    assert mock_session.headers["Accept"] == "application/json"


@pytest.mark.parametrize("omit_cache", [True, False])
def test_omit_cache_flag(mocker: MockerFixture, omit_cache: bool):
    mock_cached_session = mocker.patch("tiddl.core.api.client.CachedSession")
    TidalClient("token", "cache", omit_cache=omit_cache)
    mock_cached_session.assert_called_once_with(
        cache_name="cache", always_revalidate=omit_cache
    )


class DummyModel(BaseModel):
    foo: str


def test_fetch_success(mocker: MockerFixture, tmp_path: Path):
    mock_session = mocker.Mock()
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.from_cache = False
    mock_response.json.return_value = {"foo": "bar"}
    mock_session.get.return_value = mock_response

    mocker.patch("tiddl.core.api.client.API_URL", "https://api.test")
    client = TidalClient("token", tmp_path / "cache", debug_path=tmp_path)
    client.session = mock_session

    result = client.fetch(DummyModel, "albums/123", {"limit": 10}, expire_after=999)
    assert result.foo == "bar"

    mock_session.get.assert_called_once_with(
        "https://api.test/albums/123",
        params={"limit": 10},
        expire_after=999,
    )

    debug_file = tmp_path / "albums/123.json"
    assert debug_file.exists()

    content = json.loads(debug_file.read_text())
    assert content["status_code"] == 200
    assert content["endpoint"] == "albums/123"
    assert content["params"]["limit"] == 10
    assert content["data"]["foo"] == "bar"


def test_fetch_error_raises_api_error(mocker: MockerFixture, tmp_path: Path):
    mock_session = mocker.Mock()
    mock_response = mocker.Mock()
    mock_response.status_code = 400
    mock_response.from_cache = False
    mock_response.json.return_value = {
        "status": 400,
        "subStatus": "Bad request",
        "userMessage": "user_message",
    }
    mock_session.get.return_value = mock_response

    client = TidalClient("token", tmp_path / "cache")
    client.session = mock_session

    with pytest.raises(ApiError):
        client.fetch(DummyModel, "bad/endpoint")


def _response(mocker: MockerFixture, status: int, data: dict):
    res = mocker.Mock()
    res.status_code = status
    res.from_cache = False
    res.json.return_value = data
    return res


_UNAUTHORIZED = {"status": 401, "subStatus": "11002", "userMessage": "expired"}


def test_fetch_refreshes_token_once_on_401(mocker: MockerFixture, tmp_path: Path):
    on_expiry = mocker.Mock(return_value="new-token")
    client = TidalClient("old", tmp_path / "cache", on_token_expiry=on_expiry)
    client.session = mocker.Mock()
    client.session.get.side_effect = [
        _response(mocker, 401, _UNAUTHORIZED),
        _response(mocker, 200, {"foo": "bar"}),
    ]

    assert client.fetch(DummyModel, "albums/1").foo == "bar"
    on_expiry.assert_called_once()
    assert client.token == "new-token"


def test_fetch_does_not_loop_when_401_persists(mocker: MockerFixture, tmp_path: Path):
    on_expiry = mocker.Mock(return_value="still-bad-token")
    client = TidalClient("old", tmp_path / "cache", on_token_expiry=on_expiry)
    client.session = mocker.Mock()
    client.session.get.return_value = _response(mocker, 401, _UNAUTHORIZED)

    with pytest.raises(ApiError):
        client.fetch(DummyModel, "albums/1")

    on_expiry.assert_called_once()
    assert client.session.get.call_count == 2


def test_fetch_401_without_new_token_raises(mocker: MockerFixture, tmp_path: Path):
    on_expiry = mocker.Mock(return_value=None)
    client = TidalClient("old", tmp_path / "cache", on_token_expiry=on_expiry)
    client.session = mocker.Mock()
    client.session.get.return_value = _response(mocker, 401, _UNAUTHORIZED)

    with pytest.raises(ApiError):
        client.fetch(DummyModel, "albums/1")

    on_expiry.assert_called_once()
    assert client.session.get.call_count == 1
