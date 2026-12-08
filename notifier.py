"""Send alerts to Telegram through the Bot API.

Run this file directly to send one test message.
"""

import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()


def send_telegram_message(text: str) -> bool:
    """Send an HTML-formatted message. Returns True on success. Retries once on a temporary error."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": "true"}
    for attempt in (1, 2):
        try:
            response = requests.post(url, data=payload, timeout=15)
        except requests.RequestException as e:
            print(f"Telegram request failed (attempt {attempt}): {type(e).__name__}")
            response = None
        if response is not None and response.status_code == 200:
            return True
        if response is not None and response.status_code not in (429, 500, 502, 503, 504):
            # A permanent error (wrong token, wrong chat id, bad formatting): retrying won't help.
            print(f"Telegram send failed: {response.status_code} - {response.text[:200]}")
            return False
        time.sleep(3)
    return False


if __name__ == "__main__":
    ok = send_telegram_message("✅ Test alert from Placement Sentinel. If you see this, Telegram works.")
    print("Sent. Check Telegram." if ok else "Failed. See the error above.")
