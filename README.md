# ShadowDev — SMS Reminder System

An SMS reminder system built with Flask, using **Africa's Talking** sandbox API for SMS delivery. Users can register reminders via REST endpoints, and the system automatically sends SMS messages at the scheduled times.

## Architecture

```
┌──────────────┐       ┌──────────────┐       ┌─────────────────────┐
│   Client     │──────▶│  Flask API   │──────▶│  SQLite (file DB)   │
│ (cURL/Web)   │◀──────│  (app.py)    │◀──────│  (reminders.db)     │
└──────────────┘       └──────┬───────┘       └─────────────────────┘
                              │
                              ▼
                       ┌──────────────┐
                       │  APScheduler  │  (runs every 60s)
                       │ (scheduler.py)│
                       └──────┬───────┘
                              │
                              ▼
                       ┌──────────────┐
                       │  Africa's    │
                       │  Talking SMS │  (sandbox mode)
                       │ (sms_service)│
                       └──────────────┘
```

## Project Structure

```
ShadowDev/
├── app.py              # Flask application with REST endpoints
├── config.py           # Configuration (env vars, DB path, timezone)
├── models.py           # SQLite database layer (CRUD operations)
├── sms_service.py      # Africa's Talking SMS integration
├── scheduler.py        # APScheduler background task
├── auth.py             # API key authentication decorator
├── requirements.txt    # Python dependencies
├── render.yaml         # Render deployment configuration
├── curl_examples.sh    # cURL examples for all endpoints
└── README.md           # This file
```

## Features

- **REST API** with Flask for managing SMS reminders
- **SQLite storage** — zero-config, file-based database
- **Africa's Talking SMS** — sandbox mode (no billing)
- **APScheduler** — checks for due reminders every 60 seconds
- **API Key Auth** — write endpoints protected via `X-API-Key` header
- **Timezone-aware** — all scheduling defaults to `Africa/Nairobi`
- **Render-ready** — deploy with a single click

## Quick Start (Local)

### Prerequisites

- Python 3.10+
- An Africa's Talking sandbox account (free): https://account.africastalking.com/

### 1. Clone and install

```bash
git clone <your-repo-url>
cd ShadowDev
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set environment variables

```bash
export AT_USERNAME="sandbox"
export AT_API_KEY="atsk_your_sandbox_api_key_here"
export AT_SHORT_CODE="AfricasTalking"
export API_KEY="your-secret-api-key"
export TZ="Africa/Nairobi"
```

> **Where to find your sandbox API key:**  
> Log in to [Africa's Talking](https://account.africastalking.com/) → Go to **Settings** → **API Key** → Copy the sandbox key.

### 3. Run the server

```bash
python app.py
# or
flask run --port 5000
```

The server starts on `http://localhost:5000`.

### 4. Test with cURL examples

```bash
chmod +x curl_examples.sh
export API_KEY="your-secret-api-key"
./curl_examples.sh
```

## API Endpoints

### Health Check

```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timezone": "Africa/Nairobi",
  "timestamp": "2026-07-18T12:00:00Z"
}
```

### Register a Reminder (Write — Auth Required)

```
POST /register
Headers:
  X-API-Key: your-secret-api-key
  Content-Type: application/json
Body:
{
  "name": "Alice Kamau",
  "phone": "+254712345678",
  "reminder_text": "Take your medication",
  "scheduled_at": "2026-07-18T14:30:00"
}
```

**Response (201):**
```json
{
  "message": "Reminder registered successfully",
  "reminder": {
    "id": "a1b2c3d4-...",
    "name": "Alice Kamau",
    "phone": "+254712345678",
    "reminder_text": "Take your medication",
    "scheduled_at": "2026-07-18T11:30:00+00:00",
    "created_at": "2026-07-18T12:00:00+00:00",
    "sent": false,
    "sent_at": null
  }
}
```

> **Note:** `scheduled_at` is interpreted in `Africa/Nairobi` (UTC+3) unless you provide a timezone-aware ISO string.

### View Upcoming Reminders

```
GET /reminders?phone=+254712345678
```

Optional query parameter:
- `all=true` — include past reminders

**Response (200):**
```json
{
  "phone": "+254712345678",
  "count": 1,
  "reminders": [
    {
      "id": "a1b2c3d4-...",
      "name": "Alice Kamau",
      "phone": "+254712345678",
      "reminder_text": "Take your medication",
      "scheduled_at": "2026-07-18T11:30:00+00:00",
      "created_at": "2026-07-18T12:00:00+00:00",
      "sent": false,
      "sent_at": null
    }
  ]
}
```

### Delete a Reminder (Write — Auth Required)

```
DELETE /reminders/<reminder_id>
Headers:
  X-API-Key: your-secret-api-key
```

**Response (200):**
```json
{
  "message": "Reminder deleted successfully",
  "id": "a1b2c3d4-..."
}
```

**Response (404):**
```json
{
  "error": "Reminder not found",
  "id": "nonexistent-id"
}
```

## cURL Quick Reference

```bash
# Health check
curl http://localhost:5000/health

# Register a reminder
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-api-key" \
  -d '{
    "name": "Alice Kamau",
    "phone": "+254712345678",
    "reminder_text": "Take your medication",
    "scheduled_at": "2026-07-18T14:30:00"
  }'

# View reminders
curl "http://localhost:5000/reminders?phone=+254712345678"

# Delete a reminder
curl -X DELETE http://localhost:5000/reminders/REMINDER_ID \
  -H "X-API-Key: your-secret-api-key"
```

## Deploy to Render

### Option A: Manual Deploy

1. Push this repo to GitHub.
2. Go to [Render Dashboard](https://dashboard.render.com/) → **New Web Service**.
3. Connect your GitHub repo.
4. Set environment variables:
   - `AT_USERNAME` = `sandbox`
   - `AT_API_KEY` = `your_sandbox_api_key`
   - `AT_SHORT_CODE` = `AfricasTalking`
   - `API_KEY` = `your-secret-key` (generated or custom)
   - `TZ` = `Africa/Nairobi`
5. Deploy.

### Option B: Blueprint Deploy

Use the included `render.yaml` with [Render Blueprints](https://render.com/docs/blueprint-spec):

```bash
# Add render.yaml to your repo and use Render's "New Blueprint Instance"
```

> **Note:** Render free tier spins down after 15 minutes of inactivity. The first request after idle will take ~30 seconds to cold-start.

## Environment Variables

| Variable       | Required | Default             | Description                                |
|----------------|----------|---------------------|--------------------------------------------|
| `AT_USERNAME`  | Yes      | `sandbox`           | Africa's Talking username                  |
| `AT_API_KEY`   | Yes      | —                   | Africa's Talking API key (sandbox)         |
| `AT_SHORT_CODE`| No       | `AfricasTalking`    | Sender ID / short code                     |
| `API_KEY`      | Yes      | `dev-api-key-...`   | API key for write endpoints                |
| `TZ`           | No       | `Africa/Nairobi`    | Timezone for scheduling                    |
| `DB_PATH`      | No       | `reminders.db`      | SQLite database file path                  |
| `PORT`         | No       | `5000`              | Server port                                |

## Authentication

Write endpoints (`POST /register`, `DELETE /reminders/{id}`) require an API key:

```
X-API-Key: your-secret-api-key
```

Read endpoints (`GET /health`, `GET /reminders`) are open by default.

## Africa's Talking Sandbox Notes

- **No billing** — sandbox messages are logged but not actually delivered to phones.
- **Recipients** — sandbox only delivers to numbers you've verified in your AT dashboard.
- **Sandbox numbers** — add test numbers at: https://account.africastalking.com/ts/settings
- **Rate limits** — sandbox has rate limits; keep testing reasonable.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| SMS not received | Verify phone number in AT sandbox dashboard |
| 401 Unauthorized | Ensure `X-API-Key` header is set correctly |
| Scheduler not firing | Check logs for `APScheduler started` message |
| SQLite locked | Only use 1 gunicorn worker (free tier) |

## License

MIT
