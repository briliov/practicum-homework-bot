# Homework Status Telegram Bot

Automated Telegram bot that polls the Yandex Practicum REST API at regular intervals and sends real-time notifications when a submitted project changes its review status.

## Key Features

- **Automated API Polling:** Periodically queries the Practicum homework status endpoint (`RETRY_PERIOD = 600` seconds) using Bearer token authentication.
- **Instant Telegram Alerts:** Formats human-readable status updates (`approved`, `reviewing`, `rejected`) and delivers them directly to the target chat.
- **Fault Tolerance & Deduplication:** Handles network timeouts, invalid HTTP status codes, and malformed JSON responses gracefully, forwarding critical error alerts to Telegram without spamming duplicate messages.
- **Structured Logging:** Outputs detailed diagnostic logs (`DEBUG`, `INFO`, `ERROR`, `CRITICAL`) to stdout for easy monitoring in production environments.

## Tech Stack

- **Language:** Python 3.9+
- **Bot Framework:** `python-telegram-bot`
- **HTTP Client:** `requests`
- **Configuration:** `python-dotenv`
- **Testing & Linting:** `pytest`, `flake8`

## Project Structure

~~~text
practicum-homework-bot/
├── tests/             # Pytest unit test suite
├── constants.py       # API endpoints, polling intervals, and status mappings
├── homework.py        # Core polling loop, API client, and Telegram notifier
├── Procfile           # Process declaration for PaaS deployment
├── pytest.ini         # Pytest configuration
├── requirements.txt   # Project dependencies
└── setup.cfg          # Flake8 linter rules
~~~

## Quick Start

1. **Clone the repository and create a virtual environment:**

~~~bash
gh repo clone briliov/practicum-homework-bot
cd practicum-homework-bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
~~~

2. **Configure environment variables:**

Create a `.env` file in the project root:

~~~env
PRACTICUM_TOKEN=your_yandex_practicum_oauth_token
TELEGRAM_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
~~~

3. **Run the bot:**

~~~bash
python homework.py
~~~

4. **Run tests and linter:**

~~~bash
pytest
flake8
~~~

## Author

**Egor Briliov** — `@briliov` on GitHub
