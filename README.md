# Placement Sentinel: GitHub Actions edition

Telegram alerts for placement and internship emails, checked every 10 minutes by GitHub Actions. There's no server, nothing to keep running on a laptop, and no cloud bill.

```mermaid
flowchart LR
    A[GitHub Actions<br/>every 10 min] --> B[email_checker.py<br/>IMAP, headers only, read-only]
    B --> C[state.py<br/>skip mail already handled]
    C --> D[classifier.py<br/>trusted sender or keyword rule]
    D -->|placement mail| E[notifier.py<br/>Telegram alert]
    D -->|other mail| F[record only]
    E --> G[seen_emails.txt<br/>committed back to the repo]
    F --> G
```

## What it does

1. **Reads headers only.** Every 10 minutes, the workflow reads the headers (sender, subject, date, Message-ID) of the last 3 days of Gmail, up to 100 messages, over IMAP. The inbox is opened read-only, so mail is never marked as read or changed.
2. **Classifies by sender and subject.** Mail from a trusted placement-cell address is always flagged. Other mail is flagged if its subject has a placement keyword ("shortlisted", "drive", "interview"...) and no excluded word ("hostel", "examination"...).
3. **Alerts on Telegram.** Each flagged mail sends a Telegram message with its subject, sender and date, oldest first.
4. **Remembers what it handled.** Handled mail is recorded in `seen_emails.txt` as a SHA-256 fingerprint, never the real Message-ID, and the workflow commits that file back so the next run skips it.
5. **Retries failed alerts.** If an alert fails, that mail isn't recorded, so the next run retries it. The run also shows red, and GitHub emails you.

**First run:** the mail already in your inbox is recorded without alerts, and you get one "Placement Sentinel is connected" message. To get alerts for those mails too, set the repository variable `ALERT_ON_FIRST_RUN` to `true`.

## Files

| File | Purpose |
|---|---|
| `.github/workflows/check_inbox.yml` | Runs the check every 10 minutes, and on demand with **Run workflow** |
| `.github/workflows/tests.yml` | Runs the test suite on every push and pull request (no real Gmail or Telegram) |
| `run_once.py` | Entry point for Actions: one check, exit code 1 if anything failed |
| `main.py` | The check itself, plus a loop for running it on your own computer |
| `email_checker.py` | IMAP connection, date-window search, header-only fetch |
| `classifier.py` | **The filter rules.** Edit the three lists at the top for your college |
| `notifier.py` | Telegram Bot API, with one retry on temporary errors |
| `state.py` | Reads and writes `seen_emails.txt` (fingerprints, newest 1,000) |
| `run_filter.py` | Dry run: shows which recent mails would be flagged; sends nothing |
| `tests/` | pytest tests for all of the above, with a fake inbox and fake Telegram |
| `docs/SETUP_GUIDE.md` | Click-by-click setup, from creating the repository to the first alert |

`seen_emails.txt` doesn't exist in a fresh copy. The first run creates it.

## Setup in short

Full steps are in [`docs/SETUP_GUIDE.md`](docs/SETUP_GUIDE.md).

1. **Gmail App Password:** turn on 2-Step Verification, then create an App Password at <https://myaccount.google.com/apppasswords>.
2. **Telegram bot:** create one with [@BotFather](https://t.me/BotFather) (`/newbot`) and send your bot any message.
3. **Chat ID:** open `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy `"chat":{"id": ...}`.
4. **Secrets:** in the repository, go to **Settings → Secrets and variables → Actions → New repository secret** and add:

   | Secret | Value |
   |---|---|
   | `EMAIL_ADDRESS` | the Gmail address to watch |
   | `EMAIL_APP_PASSWORD` | the 16-character App Password (spaces are fine) |
   | `TELEGRAM_BOT_TOKEN` | the token from BotFather |
   | `TELEGRAM_CHAT_ID` | your chat ID |

5. **First run:** go to **Actions → Check placement emails → Run workflow**. You should get the "connected" message in Telegram within a minute.

## Change the filter on GitHub (no computer needed)

1. Open `classifier.py` and click the **pencil icon** (Edit this file).
2. Edit the lists:
   - `TRUSTED_SENDERS`: your placement cell's address, or part of it, in lower case
   - `PLACEMENT_KEYWORDS`: words that appear in placement subjects
   - `EXCLUDE_KEYWORDS`: words that mark false positives
3. Click **Commit changes…** → **Commit directly to the main branch** → **Commit changes**.
4. The **Tests** workflow runs on the change. The next scheduled check uses the new rules.

To see what a change would catch, run `python run_filter.py 50` on your own computer (see below).

## Run on your own computer (optional)

```bash
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env                                     # then fill in the four values
python email_checker.py      # connection test: prints the 10 newest headers
python notifier.py           # sends one test message to Telegram
python run_filter.py 50      # which of the last 50 mails would be flagged (sends nothing)
python -m pytest -q          # tests, no network needed
```

## Settings worth knowing

| Setting | Where | Default | Notes |
|---|---|---|---|
| Schedule | `check_inbox.yml` → `cron` | `*/10 * * * *` | In UTC, best effort (GitHub may delay runs when busy) |
| Repository visibility | Settings → General | Public | Public repositories get unlimited Actions minutes. A private repo has 2,000 free minutes a month, and every run counts as at least 1 minute, so use `*/30 * * * *` there |
| `ALERT_ON_FIRST_RUN` | Settings → Secrets and variables → Actions → **Variables** | not set (`false`) | `true` = alert for mail already in the inbox on the very first run |
| `VERBOSE_LOGS` | `.env` (your computer only) | `false` | Prints subjects in the logs. Don't set it on GitHub: logs of a public repository are public |
| Workflow permissions | Settings → Actions → General | Read and write | The workflow commits `seen_emails.txt`, so it needs write access to repository contents |

## Privacy and security

- **The App Password has full mailbox access.** Read-only behaviour comes from the code (`readonly=True`, `BODY.PEEK`), not from the password, so treat the password like your Gmail password. Revoke it any time at <https://myaccount.google.com/apppasswords>.
- **Secrets are encrypted** by GitHub, never printed in logs, and not available to forks.
- **Nothing private is public.** In a public repository, the logs show only counts ("3 new, 1 alert sent"), never subjects or senders, and `seen_emails.txt` holds only one-way fingerprints.
- **If a Telegram token leaks:** revoke it in @BotFather → `/mybots` → your bot → **API Token** → **Revoke**, then update the secret.

## Limitations

- **Delay:** up to 10 minutes, plus any delay in GitHub's scheduler.
- **No body:** only the sender and subject are read. The alert can't say what action is needed or whether you're on a shortlist.
- **Fixed rules:** they are tuned to one placement cell (VIT-AP CDC) and need manual upkeep.
- **Pausing:** GitHub pauses scheduled workflows in a repository with no activity for 60 days. The state commits normally count as activity. If the workflow is ever disabled, open **Actions → Check placement emails → Enable workflow**.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Run log says `Not configured yet` | The four secrets aren't added yet (Part 5 of the setup guide). The run passes on purpose until then |
| Run fails at **Run inbox check** with `LOGIN failed` / `AUTHENTICATIONFAILED` | Wrong App Password, or 2-Step Verification is off. Create a new App Password and update `EMAIL_APP_PASSWORD` |
| `Missing EMAIL_ADDRESS or EMAIL_APP_PASSWORD` | A secret is missing or misspelled. Names must match exactly |
| `Telegram send failed: 401` | Wrong bot token |
| `Telegram send failed: 400 chat not found` | Wrong chat ID, or you never messaged the bot |
| **Save seen_emails.txt** fails with `403` | Settings → Actions → General → Workflow permissions → **Read and write permissions** → Save |
| No runs every 10 minutes | Scheduled runs only start from the default branch, can lag at busy times, and stop after 60 days without activity |
| The same alert arrives twice | The save step failed after the alert was sent. Check that run's last step |

## Cost

Public repository: ₹0. Private repository: ₹0 with a 30-minute schedule. Gmail IMAP and the Telegram Bot API are free.
