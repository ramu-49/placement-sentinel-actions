from datetime import datetime

import email_checker


def test_decode_mime_words():
    assert email_checker.decode_mime_words("=?utf-8?b?5Lit5paH?=") == "中文"
    assert email_checker.decode_mime_words(None) == ""


def test_imap_date_is_english_regardless_of_locale():
    assert email_checker._imap_date(datetime(2026, 3, 5)) == "05-Mar-2026"


class FakeIMAP:
    def __init__(self):
        self.selected = None

    def select(self, box, readonly=False):
        self.selected = (box, readonly)

    def search(self, charset, *criteria):
        return "OK", [b"1 2"]

    def fetch(self, eid, spec):
        assert "BODY.PEEK" in spec  # never marks mail as read
        header = (b"Message-ID: <%s@x>\r\nFrom: a@b.com\r\nSubject: Hello %s\r\nDate: Mon\r\n\r\n" % (eid, eid))
        return "OK", [(b"1", header)]


def test_get_recent_emails_is_read_only_and_newest_first():
    imap = FakeIMAP()
    out = email_checker.get_recent_emails(imap, 10)
    assert imap.selected == ("inbox", True)
    assert [m["subject"] for m in out] == ["Hello 2", "Hello 1"]
