"""
SMS Reminder System — Main Flask Application

A REST API that lets users register SMS reminders, which are then
sent at scheduled times via Africa's Talking sandbox SMS API.

Endpoints:
    POST   /register           – Create a new reminder (auth required)
    GET    /reminders?phone=   – List upcoming reminders for a phone
    DELETE /reminders/<id>     – Delete a reminder (auth required)
    GET    /health             – Health check
"""

import logging
import os
import sys
from datetime import datetime

from flask import Flask, jsonify, request
from pytz import timezone as pytz_timezone

from auth import require_api_key
from config import TIMEZONE
from models import (
    create_reminder,
    delete_reminder,
    get_reminder_by_id,
    get_reminders_by_phone,
    init_db,
)
from scheduler import start_scheduler, stop_scheduler

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Flask app factory
# ---------------------------------------------------------------------------
app = Flask(__name__)


# ---------------------------------------------------------------------------
# Application lifecycle
# ---------------------------------------------------------------------------
@app.before_request
def _log_request():
    """Log every incoming request for debugging."""
    logger.info("%s %s", request.method, request.path)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.route("/health", methods=["GET"])
def health():
    """Simple health endpoint — also used by Render to verify the app is alive."""
    return jsonify({
        "status": "healthy",
        "timezone": TIMEZONE,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })


# ---------------------------------------------------------------------------
# POST /register  —  Create a new reminder
# ---------------------------------------------------------------------------
@app.route("/register", methods=["POST"])
@require_api_key
def register():
    """
    Create a new SMS reminder.

    Expected JSON body:
    {
        "name":           "John Doe",
        "phone":          "+254712345678",
        "reminder_text":  "Take your medication",
        "scheduled_at":   "2026-07-18T14:30:00"
    }

    - scheduled_at is interpreted in the configured timezone (Africa/Nairobi by default)
    - phone must be in international format (+<country_code><number>)
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON body"}), 400

    # --- Validation -----------------------------------------------------------
    required_fields = ["name", "phone", "reminder_text", "scheduled_at"]
    missing = [f for f in required_fields if not data.get(f)]
    if missing:
        return jsonify({
            "error": "Missing required fields",
            "missing": missing,
        }), 400

    name = str(data["name"]).strip()
    phone = str(data["phone"]).strip()
    reminder_text = str(data["reminder_text"]).strip()
    scheduled_at_raw = str(data["scheduled_at"]).strip()

    if not name or not phone or not reminder_text:
        return jsonify({"error": "Fields cannot be empty"}), 400

    # Basic phone validation — must start with +
    if not phone.startswith("+"):
        return jsonify({
            "error": "Phone must be in international format (e.g. +254712345678)"
        }), 400

    # --- Parse scheduled_at in configured timezone ----------------------------
    try:
        tz = pytz_timezone(TIMEZONE)
        naive_dt = datetime.fromisoformat(scheduled_at_raw)
        # If user already provided timezone info, convert to our tz
        if naive_dt.tzinfo is not None:
            from_zone = naive_dt.tzinfo
            local_dt = naive_dt.astimezone(tz)
        else:
            # Treat naive datetime as being in the configured timezone
            local_dt = tz.localize(naive_dt)
    except (ValueError, TypeError) as exc:
        return jsonify({
            "error": f"Invalid scheduled_at format: {exc}",
            "hint": "Use ISO 8601 format, e.g. 2026-07-18T14:30:00",
        }), 400

    # --- Create the reminder --------------------------------------------------
    reminder = create_reminder(
        name=name,
        phone=phone,
        reminder_text=reminder_text,
        scheduled_at=local_dt,
    )

    logger.info(
        "Reminder created: id=%s, phone=%s, at=%s",
        reminder["id"], phone, reminder["scheduled_at"],
    )

    return jsonify({
        "message": "Reminder registered successfully",
        "reminder": reminder,
    }), 201


# ---------------------------------------------------------------------------
# GET /reminders?phone=  —  View upcoming reminders
# ---------------------------------------------------------------------------
@app.route("/reminders", methods=["GET"])
def list_reminders():
    """
    List upcoming reminders for a given phone number.

    Query params:
        phone  (required)  — Phone number to look up
        all    (optional)  — If "true", include past reminders too
    """
    phone = request.args.get("phone", "").strip()
    if not phone:
        return jsonify({
            "error": "Missing required query parameter: phone",
            "usage": "GET /reminders?phone=+254712345678",
        }), 400

    show_all = request.args.get("all", "false").lower() == "true"
    reminders = get_reminders_by_phone(phone, upcoming_only=not show_all)

    return jsonify({
        "phone": phone,
        "count": len(reminders),
        "reminders": reminders,
    })


# ---------------------------------------------------------------------------
# DELETE /reminders/<id>  —  Delete a reminder
# ---------------------------------------------------------------------------
@app.route("/reminders/<reminder_id>", methods=["DELETE"])
@require_api_key
def remove_reminder(reminder_id):
    """
    Delete a reminder by its ID.

    Returns 404 if the reminder does not exist.
    """
    # Check it exists first for a nicer error message
    existing = get_reminder_by_id(reminder_id)
    if not existing:
        return jsonify({
            "error": "Reminder not found",
            "id": reminder_id,
        }), 404

    delete_reminder(reminder_id)
    logger.info("Reminder deleted: id=%s", reminder_id)

    return jsonify({
        "message": "Reminder deleted successfully",
        "id": reminder_id,
    })


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(405)
def method_not_allowed(_error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def internal_error(_error):
    return jsonify({"error": "Internal server error"}), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def create_app():
    """Initialise the database and start the scheduler."""
    init_db()
    logger.info("Database initialised (path=%s).", os.path.abspath("reminders.db"))
    start_scheduler()
    return app


# Start scheduler on import (needed for Render / gunicorn)
# On first import the DB is initialised and scheduler started
init_db()

# Only start the scheduler when not running in a reloader subprocess
if os.environ.get("WERKZEUG_RUN_MAIN") != "false":
    start_scheduler()

# Graceful shutdown
import atexit
atexit.register(stop_scheduler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug, use_reloader=False)
