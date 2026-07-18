"""
Configuration for the SMS Reminder System.

Environment variables:
    AT_API_KEY      - Africa's Talking API key (sandbox or production)
    AT_USERNAME     - Africa's Talking username (use 'sandbox' for sandbox mode)
    AT_SHORT_CODE   - Africa's Talking short code / alphanumeric sender ID
    API_KEY         - API key for authenticating write endpoints
    TZ              - Timezone for scheduling (default: Africa/Nairobi)
    DATABASE_URL    - (Render sets this automatically; fallback to local SQLite)
"""

import os

# Africa's Talking credentials
AT_USERNAME = os.environ.get("AT_USERNAME", "sandbox")
AT_API_KEY = os.environ.get("AT_API_KEY", "")
AT_SHORT_CODE = os.environ.get("AT_SHORT_CODE", "AfricasTalking")

# API authentication key for write endpoints
API_KEY = os.environ.get("API_KEY", "dev-api-key-change-me")

# Timezone for all scheduling operations
TIMEZONE = os.environ.get("TZ", "Africa/Nairobi")

# Database path — Render provides DATABASE_URL; locally we use a file
DATABASE_URL = os.environ.get("DATABASE_URL", "")

# If Render sets DATABASE_URL with sqlite:// prefix, extract the path
if DATABASE_URL.startswith("sqlite:///"):
    DB_PATH = DATABASE_URL.replace("sqlite:///", "", 1)
else:
    DB_PATH = os.environ.get("DB_PATH", "reminders.db")
