from pathlib import Path

import typer

from tiddl.core.api import AuthService, FileAuthStore, TidalAPI, create_api
from tiddl.core.exceptions import AuthRequiredError, CLIValidationException
from tiddl.core.models.tidal.resources import TidalResource
from tiddl.core.settings import APP_PATH, AUTH_DATA_FILE


class ContextObject:
    resources: list[TidalResource]
    auth: AuthService
    _api: TidalAPI | None
    api_omit_cache: bool
    debug_path: Path | None

    def __init__(
        self,
        api_omit_cache: bool,
        debug_path: Path | None,
    ) -> None:
        self.resources = []
        self.auth = AuthService(FileAuthStore(AUTH_DATA_FILE))
        self._api = None
        self.api_omit_cache = api_omit_cache
        self.debug_path = debug_path

    @property
    def api(self) -> TidalAPI:
        if self._api is not None:
            return self._api

        try:
            self._api = create_api(
                auth=self.auth,
                cache_path=APP_PATH / "api_cache",
                omit_cache=self.api_omit_cache,
                debug_path=self.debug_path,
            )
        except AuthRequiredError as e:
            raise CLIValidationException(
                key="CLI_VALIDATION_AUTH_DATA_EXCEPTION",
                message=f"{e.message}. Use `tiddl auth login`",
            ) from e

        return self._api


class Context(typer.Context):
    obj: ContextObject
