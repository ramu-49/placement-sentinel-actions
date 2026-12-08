from classifier import classify_email


def test_trusted_sender_is_always_important():
    assert classify_email("CDC <students.cdc2027@vitap.ac.in>", "Weekly update")["reason"] == "trusted_sender"


def test_keyword_in_subject():
    r = classify_email("hr@somecompany.com", "You're shortlisted for the next round")
    assert r == {"important": True, "reason": "keyword_match"}


def test_exclusion_beats_keyword():
    # "selection" is a keyword, "hostel" is excluded
    assert not classify_email("warden@vitap.ac.in", "Hostel room selection")["important"]


def test_newsletter_is_skipped():
    assert classify_email("news@economictimes.com", "Markets today")["reason"] == "no_match"


def test_missing_fields_do_not_crash():
    assert classify_email(None, None)["important"] is False
