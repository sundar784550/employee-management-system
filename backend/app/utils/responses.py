from flask import jsonify


def success_response(message, data=None, status_code=200):
    """Build the standard success JSON: {success, message, data}."""
    body = {"success": True, "message": message, "data": data if data is not None else {}}
    return jsonify(body), status_code


def error_response(message, status_code, errors=None):
    """Build the standard error JSON: {success, message} (plus field errors if any)."""
    body = {"success": False, "message": message}
    if errors:
        body["errors"] = errors
    return jsonify(body), status_code
