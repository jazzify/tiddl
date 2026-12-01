from pathlib import Path

from requests_cache import StrOrPath

from tiddl.core.api.api import TidalAPI
from tiddl.core.api.client import TidalClient
from tiddl.core.api.service import AuthService
from tiddl.core.api.store import FileAuthStore
from tiddl.core.constants import AUTH_FILENAME


def create_api(
    auth: AuthService,
    cache_path: StrOrPath,
    omit_cache: bool = False,
    debug_path: Path | None = None,
) -> TidalAPI:
    """
    Build a `TidalAPI` for the logged in user. The client refreshes
    and persists the token through `auth` when Tidal rejects it.

    Raises `AuthRequiredError` when the user is not (fully) logged in.
    """
    credentials = auth.require()

    client = TidalClient(
        token=credentials.token,
        cache_name=cache_path,
        omit_cache=omit_cache,
        debug_path=debug_path,
        on_token_expiry=auth.refresh_access_token,
    )

    return TidalAPI(client, credentials.user_id, credentials.country_code)


def create_api_from_dir(
    app_dir: Path, omit_cache: bool = False, debug: bool = False
) -> TidalAPI:
    """
    Shortcut for scripts: use the `auth.json` written by `tiddl auth login`
    in `app_dir` (e.g. `~/.tiddl`) and cache requests there.
    """
    return create_api(
        auth=AuthService(FileAuthStore(app_dir / AUTH_FILENAME)),
        cache_path=app_dir / "api_cache",
        omit_cache=omit_cache,
        debug_path=app_dir / "api_debug" if debug else None,
    )
