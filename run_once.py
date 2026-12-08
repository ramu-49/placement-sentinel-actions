"""Entry point for GitHub Actions: one inbox check, then exit.

Exit code 1 if any alert failed or the check crashed, so the run shows red in the Actions tab
and GitHub emails you, instead of failing silently.

If none of the four secrets is set yet (a brand-new repository), the run just says so and
exits successfully, so scheduled runs don't fail before setup is finished.
"""

import os
import sys

from main import run_one_check

REQUIRED = ("EMAIL_ADDRESS", "EMAIL_APP_PASSWORD", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")

if __name__ == "__main__":
    missing = [name for name in REQUIRED if not os.getenv(name)]
    if len(missing) == len(REQUIRED):
        print("Not configured yet: add the four secrets under Settings > Secrets and variables > Actions.")
        sys.exit(0)
    if missing:
        print(f"Missing secrets: {', '.join(missing)}")
        sys.exit(1)
    try:
        failed = run_one_check()
    except Exception as e:
        print(f"Check failed: {type(e).__name__}: {e}")
        sys.exit(1)
    sys.exit(1 if failed else 0)
