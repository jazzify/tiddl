"""
App directory, auth file and config used by the CLI.

Importing this module creates the app directory and reads `config.toml`,
which is why `tiddl.core` never imports it.
"""

from tiddl.core.constants import AUTH_FILENAME, CONFIG_FILENAME
from tiddl.core.settings import create_app_path, load_config_file

APP_PATH = create_app_path()
AUTH_DATA_FILE = APP_PATH / AUTH_FILENAME
CONFIG = load_config_file(APP_PATH / CONFIG_FILENAME)
