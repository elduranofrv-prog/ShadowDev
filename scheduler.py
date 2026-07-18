"""
APScheduler-based background scheduler.

Runs every 60 seconds, checks for pending reminders, and fires
SMS messages via the Africa's Talking SMS service.
"""

import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config import TIMEZONE
from models import get_pending_reminders, mark_reminder_sent
from sms_service import send_reminder_sms

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler | None = None


def process_reminders():
    """
    Called every minute by APScheduler.
    Fetches all reminders whose scheduled_at <= now and sends them.
    """
    logger.info("Scheduler tick — checking for pending reminders…")

    pending = get_pending_reminders()
    if not pending:
        logger.debug("No pending reminders this tick.")
        return

    logger.info("Found %d pending reminder(s).", len(pending))

    for reminder in pending:
        logger.info(
            "Firing reminder %s for %s (%s)",
            reminder["id"],
            reminder["name"],
            reminder["phone"],
        )

        result = send_reminder_sms(
            phone=reminder["phone"],
            name=reminder["name"],
            reminder_text=reminder["reminder_text"],
        )

        if result["success"]:
            mark_reminder_sent(reminder["id"])
            logger.info("Reminder %s marked as sent.", reminder["id"])
        else:
            logger.warning(
                "Reminder %s failed to send: %s", reminder["id"], result["message"]
            )
            # Will be retried on the next tick


def start_scheduler():
    """
    Create and start the background scheduler.
    Safe to call multiple times — only starts once.
    """
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        logger.warning("Scheduler is already running.")
        return

    _scheduler = BackgroundScheduler(timezone=TIMEZONE)
    _scheduler.add_job(
        process_reminders,
        trigger=IntervalTrigger(minutes=1),
        id="check_reminders",
        name="Check and fire SMS reminders",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("APScheduler started (timezone=%s, interval=60s).", TIMEZONE)


def stop_scheduler():
    """Gracefully shut down the scheduler."""
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("APScheduler shut down.")
        _scheduler = None
