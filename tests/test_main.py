"""run_one_check with a fake inbox and a fake Telegram: no network."""
import main
import state

MAILS = [  # newest first, as get_recent_emails returns them
    {"message_id": "<3@x>", "from": "hr@acme.com", "subject": "Interview schedule <Round 2>", "date": "Mon"},
    {"message_id": "<2@x>", "from": "news@paper.com", "subject": "Markets today", "date": "Mon"},
    {"message_id": "<1@x>", "from": "students.cdc2027@vitap.ac.in", "subject": "Drive & registration", "date": "Sun"},
]


def setup(monkeypatch, mails, telegram_ok=True):
    sent = []
    monkeypatch.setattr(main, "connect_to_inbox", lambda: type("M", (), {"logout": lambda self: None})())
    monkeypatch.setattr(main, "get_recent_emails", lambda mail, n, days: list(mails))

    def fake_send(text):
        sent.append(text)
        return telegram_ok
    monkeypatch.setattr(main, "send_telegram_message", fake_send)
    return sent


def test_first_run_records_without_alerts(seen_file, monkeypatch):
    sent = setup(monkeypatch, MAILS)
    assert main.run_one_check() == 0
    assert len(sent) == 1 and "connected" in sent[0]
    assert len(state.load()) == 3


def test_first_run_can_alert_when_asked(seen_file, monkeypatch):
    monkeypatch.setenv("ALERT_ON_FIRST_RUN", "true")
    sent = setup(monkeypatch, MAILS)
    main.run_one_check()
    assert len(sent) == 2


def test_alerts_oldest_first_escaped_and_only_once(seen_file, monkeypatch):
    state.save([])  # not a first run
    sent = setup(monkeypatch, MAILS)
    assert main.run_one_check() == 0
    assert len(sent) == 2
    assert "Drive &amp; registration" in sent[0]          # oldest first, HTML-escaped
    assert "Interview schedule &lt;Round 2&gt;" in sent[1]
    sent.clear()
    main.run_one_check()                                  # same inbox again
    assert sent == []


def test_failed_alert_is_retried_next_run(seen_file, monkeypatch):
    state.save([])
    setup(monkeypatch, MAILS, telegram_ok=False)
    assert main.run_one_check() == 2                      # both placement alerts failed
    assert state.load() == [state.fingerprint("<2@x>")]   # only the skipped newsletter is recorded
    sent = setup(monkeypatch, MAILS, telegram_ok=True)
    assert main.run_one_check() == 0
    assert len(sent) == 2


def test_logs_do_not_contain_subjects(seen_file, monkeypatch, capsys):
    state.save([])
    setup(monkeypatch, MAILS)
    main.run_one_check()
    out = capsys.readouterr().out
    assert "Interview" not in out and "acme" not in out
