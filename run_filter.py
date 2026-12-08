"""Dry run for tuning the filter: shows which recent emails WOULD be flagged. Sends nothing, records nothing.

    python run_filter.py          # last 15 messages
    python run_filter.py 50       # last 50 messages

Run it on your own computer (it prints subjects), not in a public workflow.
"""

import sys

from classifier import classify_email
from email_checker import connect_to_inbox, get_recent_emails


def run(count: int = 15):
    mail = connect_to_inbox()
    emails = get_recent_emails(mail, count)
    mail.logout()
    flagged = 0
    for e in emails:
        result = classify_email(e["from"], e["subject"])
        mark = "IMPORTANT" if result["important"] else "skip     "
        flagged += result["important"]
        print(f"[{mark}] {e['subject']}\n            from {e['from']}  ({result['reason']})")
    print(f"\n{flagged} of {len(emails)} would be flagged.")


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 15)
