import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def seen_file(tmp_path, monkeypatch):
    """Point state.py at a temporary seen_emails.txt."""
    import state
    path = tmp_path / "seen_emails.txt"
    monkeypatch.setattr(state, "SEEN_FILE", str(path))
    return path
