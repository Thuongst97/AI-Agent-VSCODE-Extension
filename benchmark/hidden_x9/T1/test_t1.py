from can_log import Frame, parse_line, parse_file

def test_basic():
    f = parse_line("(1701234567.123456) can0 1A0#DEADBEEF")
    assert f == Frame(ts=1701234567.123456, channel="can0", can_id=0x1A0,
                      data=bytes.fromhex("DEADBEEF"), is_extended=False, is_fd=False)

def test_empty_data_and_channel():
    f = parse_line("(1.000000) vcan1 7FF#")
    assert f.data == b"" and f.can_id == 0x7FF and f.channel == "vcan1"

def test_lowercase_hex():
    assert parse_line("(2.5) can0 1a0#deadbeef").data == bytes.fromhex("deadbeef")

def test_whitespace():
    f = parse_line("   (1.0) can0 123#01  \n")
    assert f is not None and f.data == b"\x01"

def test_invalid():
    for bad in ["", "garbage", "(1.0) can0 1A0#DEADBEE", "(abc) can0 1A0#00",
                "(1.0) can0 XYZ#00", "(1.0) can0 1A0", "(1.0) can0 1A0#00112233445566778899"]:
        assert parse_line(bad) is None, bad

def test_parse_file():
    lines = ["(1.0) can0 100#01", "junk", "", "(2.0) can0 101#0203"]
    fs = parse_file(lines)
    assert [f.can_id for f in fs] == [0x100, 0x101]
