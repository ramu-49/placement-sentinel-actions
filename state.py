"""Remember which emails were already handled, in seen_emails.txt.

The file is committed back to the repository by the workflow, so it survives between runs.
Only a SHA-256 fingerprint of each Message-ID is stored (16 hex characters), never the
Message-ID itself, so the file reveals nothing about the inbox even in a public repository.
Lines from older versions that stored raw Message-IDs ("<...@...>") are converted on load.
"""

import hashlib
import os

SEEN_FILE = os.getenv("SEEN_FILE", "seen_emails.txt")
MAX_SEEN = 1000  # keep the newest 1000 fingerprints; older mail is outside the 3-day window anyway


def fingerprint(message_id: str) -> str:
    return hashlib.sha256(message_id.strip().encode("utf-8")).hexdigest()[:16]


def exists(path: str = None) -> bool:
    return os.path.exists(path or SEEN_FILE)


def load(path: str = None) -> list:
    """Fingerprints in file order (oldest first)."""
    try:
        with open(path or SEEN_FILE, encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return []
    return [fingerprint(line) if "@" in line or line.startswith("<") else line for line in lines]


def save(fingerprints: list, path: str = None) -> None:
    """Write the newest MAX_SEEN fingerprints, without duplicates, keeping order."""
    unique = list(dict.fromkeys(fingerprints))[-MAX_SEEN:]
    with open(path or SEEN_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(unique) + ("\n" if unique else ""))
