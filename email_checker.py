"""Read recent email headers from Gmail over IMAP, without changing anything in the mailbox.

- Logs in with a Gmail App Password (IMAP over SSL, port 993).
- Opens the inbox read-only and fetches headers with BODY.PEEK, so mails are never marked as read.
- Searches by date window (last few days) instead of "last N", so a burst of mail between two
  runs cannot push a placement mail out of view.
- Downloads only four header fields: Message-ID, From, Subject, Date.

Run this file directly to test the connection: it prints the 10 newest headers.
"""

import email
import imaplib
import os
from datetime import datetime, timedelta, timezone
from email.header import decode_header

from dotenv import load_dotenv

load_dotenv()  # reads .env when running on your own computer; GitHub Actions uses secrets instead

IMAP_HOST = "imap.gmail.com"
IMAP_PORT = 993
_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def decode_mime_words(value):
    """Decode RFC 2047 encoded headers (e.g. non-English subjects) into plain text."""
    if not value:
        return ""
    out = ""
    for part, encoding in decode_header(value):
        if isinstance(part, bytes):
            try:
                out += part.decode(encoding or "utf-8", errors="ignore")
            except LookupError:  # unknown charset name in a header
                out += part.decode("utf-8", errors="ignore")
        else:
            out += part
    return out


def connect_to_inbox():
    address = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_APP_PASSWORD")
    if not address or not password:
        raise ValueError(
            "Missing EMAIL_ADDRESS or EMAIL_APP_PASSWORD. On GitHub, add them under "
            "Settings > Secrets and variables > Actions. Locally, copy .env.example to .env."
        )
    mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, timeout=60)
    mail.login(address, password.replace(" ", ""))  # app passwords are shown with spaces
    return mail


def _imap_date(dt):
    # IMAP needs English month names; strftime("%b") depends on the machine's locale.
    return f"{dt.day:02d}-{_MONTHS[dt.month - 1]}-{dt.year}"


def get_recent_emails(mail, num_emails=100, since_days=3):
    """Return up to num_emails headers from the last since_days days, newest first:
    [{"message_id", "from", "subject", "date"}, ...]"""
    mail.select("inbox", readonly=True)
    since = _imap_date(datetime.now(timezone.utc) - timedelta(days=since_days))
    status, data = mail.search(None, "SINCE", since)
    if status != "OK" or not data or not data[0]:
        return []

    results = []
    for eid in reversed(data[0].split()[-num_emails:]):
        status, msg_data = mail.fetch(eid, "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID FROM SUBJECT DATE)])")
        if status != "OK" or not msg_data or not isinstance(msg_data[0], tuple):
            continue
        msg = email.message_from_bytes(msg_data[0][1])
        results.append({
            "message_id": (msg.get("Message-ID") or f"no-id-{eid.decode()}").strip(),
            "from": decode_mime_words(msg.get("From")),
            "subject": decode_mime_words(msg.get("Subject")),
            "date": msg.get("Date") or "",
        })
    return results


if __name__ == "__main__":
    box = connect_to_inbox()
    print("Connected. Newest 10 headers from the last 3 days:\n")
    for e in get_recent_emails(box, 10):
        print(f"{e['date']}\n  From:    {e['from']}\n  Subject: {e['subject']}\n")
    box.logout()
