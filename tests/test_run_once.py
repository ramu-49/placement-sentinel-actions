import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ("EMAIL_ADDRESS", "EMAIL_APP_PASSWORD", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")


def run(env_extra, tmp_path):
    env = {k: v for k, v in os.environ.items() if k not in KEYS}
    env.update(env_extra, SEEN_FILE=str(tmp_path / "seen.txt"))
    return subprocess.run([sys.executable, "run_once.py"], cwd=ROOT, env=env,
                          capture_output=True, text=True, timeout=60)


def test_unconfigured_repository_passes_quietly(tmp_path):
    r = run({}, tmp_path)
    assert r.returncode == 0 and "Not configured yet" in r.stdout


def test_partly_configured_repository_fails(tmp_path):
    r = run({"EMAIL_ADDRESS": "a@b.com"}, tmp_path)
    assert r.returncode == 1 and "EMAIL_APP_PASSWORD" in r.stdout
