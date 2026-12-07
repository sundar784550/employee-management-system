from functools import wraps

from flask import request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import SECRET_KEY, TOKEN_MAX_AGE_SECONDS
from app.utils.responses import error_response

serializer = URLSafeTimedSerializer(SECRET_KEY)


def create_token(user_id):
    """Create a signed token that contains the user id."""
    return serializer.dumps({"user_id": user_id})


def is_valid_token(token):
    """Check the signature and the expiry time of a token."""
    try:
        serializer.loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
        return True
    except (BadSignature, SignatureExpired):
        return False


def login_required(view_function):
    """Decorator: the request must carry 'Authorization: Bearer <token>'."""

    @wraps(view_function)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer ") or not is_valid_token(header[7:]):
            return error_response("Please log in to continue", 401)
        return view_function(*args, **kwargs)

    return wrapper
