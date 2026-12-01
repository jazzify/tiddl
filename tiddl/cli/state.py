"""
The `Tiddl` instance shared by all CLI commands.

The app callback calls `init_tiddl()` once with the global options, commands
call `get_tiddl()`. Commands never create clients, stores or pipelines.
"""

from tiddl.cli.settings import APP_PATH, CONFIG
from tiddl.core.exceptions import AuthRequiredError, CLIValidationException
from tiddl.core.tiddl import Tiddl

_tiddl: Tiddl | None = None


def init_tiddl(*, omit_cache: bool, debug: bool) -> Tiddl:
    global _tiddl
    _tiddl = Tiddl.from_dir(APP_PATH, config=CONFIG, omit_cache=omit_cache, debug=debug)
    return _tiddl


def get_tiddl() -> Tiddl:
    if _tiddl is None:
        raise RuntimeError("Tiddl is not initialized, call init_tiddl() first")
    return _tiddl


def get_authenticated_tiddl() -> Tiddl:
    """`get_tiddl()` for commands that talk to Tidal, with a CLI friendly error."""
    tiddl = get_tiddl()

    try:
        tiddl.auth.require()
    except AuthRequiredError as e:
        raise CLIValidationException(
            key="CLI_VALIDATION_AUTH_DATA_EXCEPTION",
            message=f"{e.message}. Use `tiddl auth login`",
        ) from e

    return tiddl
