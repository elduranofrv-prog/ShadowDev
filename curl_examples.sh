#!/usr/bin/env bash
# ===========================================================================
# SMS Reminder System — cURL Examples
# ===========================================================================
#
# Prerequisites:
#   1. The server is running (locally or deployed).
#   2. Set the variables below to match your environment.
#
# Usage:
#   chmod +x curl_examples.sh
#   ./curl_examples.sh
# ===========================================================================

BASE_URL="${BASE_URL:-http://localhost:5000}"
API_KEY="${API_KEY:-dev-api-key-change-me}"

echo "============================================="
echo "  SMS Reminder API — cURL Examples"
echo "  Base URL: $BASE_URL"
echo "============================================="

# -------------------------------------------------------------------------
# 1. Health Check
# -------------------------------------------------------------------------
echo ""
echo "--- 1. Health Check (GET /health) ---"
curl -s -X GET "${BASE_URL}/health" | python3 -m json.tool

# -------------------------------------------------------------------------
# 2. Register a Reminder (POST /register)
# -------------------------------------------------------------------------
echo ""
echo "--- 2. Register a Reminder (POST /register) ---"
# Schedule for 2 minutes from now
SCHEDULED_AT=$(python3 -c "
from datetime import datetime, timedelta
dt = datetime.now() + timedelta(minutes=2)
print(dt.strftime('%Y-%m-%dT%H:%M:%S'))
")
echo "Scheduling reminder at: $SCHEDULED_AT"

curl -s -X POST "${BASE_URL}/register" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${API_KEY}" \
  -d "{
    \"name\": \"Alice Kamau\",
    \"phone\": \"+254712345678\",
    \"reminder_text\": \"Take your afternoon medication\",
    \"scheduled_at\": \"${SCHEDULED_AT}\"
  }" | python3 -m json.tool

# -------------------------------------------------------------------------
# 3. Register Another Reminder (POST /register)
# -------------------------------------------------------------------------
echo ""
echo "--- 3. Register Another Reminder (POST /register) ---"
SCHEDULED_AT2=$(python3 -c "
from datetime import datetime, timedelta
dt = datetime.now() + timedelta(minutes=5)
print(dt.strftime('%Y-%m-%dT%H:%M:%S'))
")
echo "Scheduling reminder at: $SCHEDULED_AT2"

curl -s -X POST "${BASE_URL}/register" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${API_KEY}" \
  -d "{
    \"name\": \"Alice Kamau\",
    \"phone\": \"+254712345678\",
    \"reminder_text\": \"Team stand-up meeting in 10 minutes\",
    \"scheduled_at\": \"${SCHEDULED_AT2}\"
  }" | python3 -m json.tool

# -------------------------------------------------------------------------
# 4. View Upcoming Reminders (GET /reminders?phone=)
# -------------------------------------------------------------------------
echo ""
echo "--- 4. View Upcoming Reminders (GET /reminders?phone=+254712345678) ---"
curl -s -X GET "${BASE_URL}/reminders?phone=%2B254712345678" | python3 -m json.tool

# -------------------------------------------------------------------------
# 5. View All Reminders (including past)
# -------------------------------------------------------------------------
echo ""
echo "--- 5. View All Reminders (GET /reminders?phone=...&all=true) ---"
curl -s -X GET "${BASE_URL}/reminders?phone=%2B254712345678&all=true" | python3 -m json.tool

# -------------------------------------------------------------------------
# 6. Delete a Reminder (DELETE /reminders/<id>)
# -------------------------------------------------------------------------
echo ""
echo "--- 6. Delete a Reminder ---"
# First, get the list and grab the first ID
REMINDER_ID=$(curl -s "${BASE_URL}/reminders?phone=%2B254712345678" | \
  python3 -c "
import sys, json
data = json.load(sys.stdin)
if data['reminders']:
    print(data['reminders'][0]['id'])
else:
    print('NO_REMINDERS')
")

if [ "$REMINDER_ID" = "NO_REMINDERS" ]; then
    echo "No reminders to delete."
else
    echo "Deleting reminder: $REMINDER_ID"
    curl -s -X DELETE "${BASE_URL}/reminders/${REMINDER_ID}" \
      -H "X-API-Key: ${API_KEY}" | python3 -m json.tool
fi

# -------------------------------------------------------------------------
# 7. Auth error — missing API key (should return 401)
# -------------------------------------------------------------------------
echo ""
echo "--- 7. Auth Error: Missing API Key (POST /register without X-API-Key) ---"
curl -s -X POST "${BASE_URL}/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bob",
    "phone": "+254700000000",
    "reminder_text": "Should fail",
    "scheduled_at": "2099-01-01T00:00:00"
  }' | python3 -m json.tool

# -------------------------------------------------------------------------
# 8. Validation error — missing fields (should return 400)
# -------------------------------------------------------------------------
echo ""
echo "--- 8. Validation Error: Missing Fields ---"
curl -s -X POST "${BASE_URL}/register" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${API_KEY}" \
  -d '{"name": "Bob"}' | python3 -m json.tool

# -------------------------------------------------------------------------
# 9. Delete non-existent reminder (should return 404)
# -------------------------------------------------------------------------
echo ""
echo "--- 9. Delete Non-Existent Reminder (404) ---"
curl -s -X DELETE "${BASE_URL}/reminders/nonexistent-uuid-here" \
  -H "X-API-Key: ${API_KEY}" | python3 -m json.tool

echo ""
echo "============================================="
echo "  All examples complete!"
echo "============================================="
