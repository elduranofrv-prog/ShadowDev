"""
API key authentication for write endpoints.

Write endpoints (POST /register, DELETE /reminders/{id}) require
a valid API key passed via the X-API-Key header.
"""

from functools import wraps

from flask import jsonify, request

from config import API_KEY


def require_api_key(f):
    """
    Decorator that enforces API key authentication.

    Checks the X-API-Key header against the configured API_KEY.
    Returns 401 if missing, 403 if invalid.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        provided_key = request.headers.get("X-API-Key")

        if not provided_key:
            return jsonify({
                "error": "Missing X-API-Key header",
                "message": "Provide your API key via the X-API-Key header."
            }), 401

        if provided_key != API_KEY:
            return jsonify({
                "error": "Invalid API key",
                "message": "The provided API key is not valid."
            }), 403

        return f(*args, **kwargs)

    return decorated
