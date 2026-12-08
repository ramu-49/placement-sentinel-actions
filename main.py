"""One inbox check, and a loop for running it on your own computer.

Each check:
1. Reads the headers of mail from the last 3 days (up to 100 messages).
2. Skips mail already handled (fingerprints in seen_emails.txt).
3. Classifies the new mail by sender and subject.
4. Sends a Telegram alert for each placement mail, oldest first.
5. Records every handled mail. A mail whose alert failed is NOT recorded, so the next run retries it.

First run: if seen_emails.txt doesn't exist yet, the current mail is recorded without alerts and a
single "connected" message is sent. This avoids a burst of alerts for mail you have already seen.
Set ALERT_ON_FIRST_RUN=true to get alerts for those mails as well.

Logs never contain subjects or senders (GitHub Actions logs of a public repository are public);
set VERBOSE_LOGS=true on your own computer to see them.
"""

import html
import os
import time
from datetime import datetime

import state
from classifier import classify_email
from email_checker import connect_to_inbox, get_recent_emails
from notifier import send_telegram_message

NUM_EMAILS_TO_CHECK = 100
SINCE_DAYS = 3
CHECK_INTERVAL_SECONDS = 10 * 60  # only used by the local loop


def _flag(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in ("1", "true", "yes")


def format_alert(info: dict, reason: str) -> str:
    return (
        "📢 <b>New placement update</b>\n\n"
        f"<b>Subject:</b> {html.escape(info.get('subject') or '(no subject)')}\n"
        f"<b>From:</b> {html.escape(info.get('from') or '')}\n"
        f"<b>Date:</b> {html.escape(info.get('date') or '')}\n\n"
        f"<i>Flagged via: {html.escape(reason or '')}</i>"
    )


def run_one_check() -> int:
    """Run one check. Returns the number of alerts that failed to send (0 = all good)."""
    verbose = _flag("VERBOSE_LOGS")
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Checking inbox...")

    first_run = not state.exists()
    seen = state.load()
    seen_set = set(seen)

    mail = connect_to_inbox()
    try:
        emails = get_recent_emails(mail, NUM_EMAILS_TO_CHECK, SINCE_DAYS)
    finally:
        try:
            mail.logout()
        except Exception:
            pass
    print(f"  {len(emails)} messages in the last {SINCE_DAYS} days.")

    if first_run and not _flag("ALERT_ON_FIRST_RUN"):
        state.save(seen + [state.fingerprint(e["message_id"]) for e in reversed(emails)])
        important = sum(1 for e in emails if classify_email(e["from"], e["subject"])["important"])
        ok = send_telegram_message(
            "✅ <b>Placement Sentinel is connected.</b>\n"
            f"Recorded {len(emails)} recent messages ({important} placement-related) without alerting. "
            "You'll get an alert for every new placement mail from now on."
        )
        print(f"  First run: recorded {len(emails)} messages without alerts.")
        return 0 if ok else 1

    sent = failed = new = 0
    for e in reversed(emails):  # oldest first, so alerts arrive in order
        fp = state.fingerprint(e["message_id"])
        if fp in seen_set:
            continue
        new += 1
        result = classify_email(e["from"], e["subject"])
        if result["important"]:
            if send_telegram_message(format_alert(e, result["reason"])):
                sent += 1
                print(f"  Alert sent ({result['reason']})" + (f": {e['subject']}" if verbose else ""))
            else:
                failed += 1
                print("  Alert FAILED, will retry next run" + (f": {e['subject']}" if verbose else ""))
                continue  # not recorded, so it is retried
        elif verbose:
            print(f"  skip: {e['subject']}")
        seen.append(fp)
        seen_set.add(fp)

    state.save(seen)
    print(f"  Done. {new} new, {sent} alerts sent, {failed} failed.")
    return failed


def run_forever():
    print("Placement Sentinel running. Press Ctrl+C to stop.\n")
    while True:
        try:
            run_one_check()
        except Exception as e:  # keep the loop alive through a network hiccup
            print(f"  Error during check: {e}")
        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    run_forever()
