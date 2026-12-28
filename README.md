# Homework Status Telegram Bot

<!-- TECH_STACK:START layout="inline" -->
<p>
  <a href="https://github.com/briliov?tab=repositories&topic=python"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/python.svg" alt="PYTHON" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=requests"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/requests.svg" alt="REQUESTS" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=telegram"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/telegram.svg" alt="TELEGRAM" vspace="4" hspace="3"></a>
</p>
<!-- TECH_STACK:END -->


Automated Telegram bot that polls the Yandex Practicum REST API at regular intervals and sends real-time notifications when a submitted project changes its review status.

## Key Features

- **Automated API Polling:** Periodically queries the Practicum homework status endpoint (`RETRY_PERIOD = 600` seconds) using Bearer token authentication.
- **Instant Telegram Alerts:** Formats human-readable status updates (`approved`, `reviewing`, `rejected`) and delivers them directly to the target chat.
- **Fault Tolerance & Deduplication:** Handles network timeouts, invalid HTTP status codes, and malformed JSON responses gracefully, forwarding critical error alerts to Telegram without spamming duplicate messages.
- **Structured Logging:** Outputs detailed diagnostic logs (`DEBUG`, `INFO`, `ERROR`, `CRITICAL`) to stdout for easy monitoring in production environments.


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
