"""
Africa's Talking SMS service integration.

Handles sending SMS messages via the Africa's Talking Python SDK.
Defaults to sandbox mode — no billing is triggered.
"""

import logging

import africastalking

from config import AT_API_KEY, AT_SHORT_CODE, AT_USERNAME

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Initialize the Africa's Talking SDK
# ---------------------------------------------------------------------------

_sms = None


def _get_sms_service():
    """
    Lazily initialise and return the AT SMS service object.
    Caches it on the module level after the first call.
    """
    global _sms
    if _sms is None:
        africastalking.initialize(AT_USERNAME, AT_API_KEY)
        _sms = africastalking.SMS
        logger.info(
            "Africa's Talking SDK initialised (username=%s, mode=%s)",
            AT_USERNAME,
            "sandbox" if AT_USERNAME == "sandbox" else "production",
        )
    return _sms


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def send_sms(recipients: list[str], message: str) -> dict:
    """
    Send an SMS to one or more recipients via Africa's Talking.

    Args:
        recipients: List of phone numbers in international format
                    (e.g. ["+254712345678"]).
        message:    The SMS body text.

    Returns:
        dict with keys:
            success  (bool)
            message  (str)   – human-readable summary
            details  (dict)  – raw response from AT (if available)
    """
    if not AT_API_KEY:
        logger.error("AT_API_KEY is not set — cannot send SMS")
        return {
            "success": False,
            "message": "AT_API_KEY is not configured",
            "details": None,
        }

    sms = _get_sms_service()

    try:
        response = sms.send_message(
            recipients=recipients,
            message=message,
            short_code=AT_SHORT_CODE,
        )
        logger.info("SMS sent to %s: %s", recipients, response)
        return {
            "success": True,
            "message": "SMS queued successfully",
            "details": response,
        }

    except Exception as exc:
        logger.exception("Failed to send SMS to %s", recipients)
        return {
            "success": False,
            "message": str(exc),
            "details": None,
        }


def send_reminder_sms(phone: str, name: str, reminder_text: str) -> dict:
    """
    Send a reminder SMS, prepending a greeting with the user's name.

    Args:
        phone:         Recipient phone number.
        name:          User's name for the greeting.
        reminder_text: The reminder content.

    Returns:
        Same dict structure as send_sms().
    """
    message = f"Hi {name}, this is your reminder: {reminder_text}"
    return send_sms(recipients=[phone], message=message)
