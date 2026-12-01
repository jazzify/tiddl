from tiddl.core.api import create_api_from_dir
from tiddl.core.settings import APP_PATH

# !! remember to be logged in, use `tiddl auth login`
# it will save auth token in /home_directory/.tiddl/auth.json
#
# `create_api_from_dir` reads that file, caches requests in the same
# directory and refreshes the token on its own when it expires.
# It raises `AuthRequiredError` if you are not logged in.

api = create_api_from_dir(APP_PATH)

if __name__ == "__main__":
    # make the API call
    session = api.get_session()

    # every data from the api is `pydantic` model
    print(f"session id: {session.sessionId}")

    # see every available endpoint at `tiddl.core.api`
