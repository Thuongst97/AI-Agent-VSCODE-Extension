from can_log import parse_line

def test_fd():
    f = parse_line("(1.0) can0 1A0##1DEADBEEF")
    assert f.is_fd and f.can_id == 0x1A0 and f.data == bytes.fromhex("DEADBEEF")

def test_fd_empty_and_64():
    assert parse_line("(1.0) can0 1A0##1").data == b""
    assert len(parse_line("(1.0) can0 1A0##0" + "AB" * 64).data) == 64
    assert parse_line("(1.0) can0 1A0##0" + "AB" * 65) is None
    assert parse_line("(1.0) can0 1A0##") is None

def test_extended():
    f = parse_line("(1.0) can0 12345678#00")
    assert f.is_extended and f.can_id == 0x12345678
    assert parse_line("(1.0) can0 1FFFFFFF#").can_id == 0x1FFFFFFF
    assert parse_line("(1.0) can0 20000000#00") is None

def test_id_length_rules():
    assert parse_line("(1.0) can0 800#00") is None
    assert parse_line("(1.0) can0 1A#00") is None
    assert parse_line("(1.0) can0 12345#00") is None
    assert parse_line("(1.0) can0 1A0#00").is_extended is False
