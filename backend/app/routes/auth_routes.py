from flask import Blueprint, request

from app.services.auth_service import check_login
from app.utils.auth import create_token, login_required
from app.utils.responses import error_response, success_response

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    username = str(body.get("username", "")).strip()
    password = str(body.get("password", ""))

    if not username or not password:
        return error_response("Username and password are required", 400)

    user = check_login(username, password)
    if user is None:
        return error_response("Invalid username or password", 401)

    data = {"token": create_token(user["id"]), "username": user["username"]}
    return success_response("Login successful", data)


@auth_bp.post("/logout")
@login_required
def logout():
    # Tokens are not stored on the server, so logging out simply means the
    # frontend deletes its copy of the token.
    return success_response("Logout successful")
