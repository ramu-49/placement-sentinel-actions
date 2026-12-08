import state


def test_fingerprint_is_short_and_stable():
    a = state.fingerprint("<abc@mail.gmail.com>")
    assert a == state.fingerprint(" <abc@mail.gmail.com> ") and len(a) == 16
    assert "@" not in a


def test_save_and_load_keep_order_and_drop_duplicates(seen_file):
    state.save(["a1", "b2", "a1", "c3"])
    assert state.load() == ["a1", "b2", "c3"]


def test_old_raw_message_ids_are_converted(seen_file):
    seen_file.write_text("<old@mail.gmail.com>\n")
    assert state.load() == [state.fingerprint("<old@mail.gmail.com>")]


def test_file_is_capped(seen_file, monkeypatch):
    monkeypatch.setattr(state, "MAX_SEEN", 3)
    state.save([str(i) for i in range(10)])
    assert state.load() == ["7", "8", "9"]
