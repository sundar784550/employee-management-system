from werkzeug.security import check_password_hash

from app.database import fetch_one


def check_login(username, password):
    """Return the user row if the username and password are correct, else None."""
    user = fetch_one(
        "SELECT id, username, password_hash FROM users WHERE username = %s", (username,)
    )
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None
