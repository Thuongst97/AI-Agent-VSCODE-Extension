import pytest
from someip import build_message, parse_message, SomeIpHeader

def test_build_parse():
    m = build_message(0x1234, 0x0001, 0x0010, 0x0001, b"\x01\x02\x03")
    assert len(m) == 19
    h, p = parse_message(m)
    assert p == b"\x01\x02\x03" and h.length == 11 and h.service_id == 0x1234
    assert h.protocol_version == 1 and h.message_type == 0 and h.interface_version == 1

def test_build_kwargs():
    m = build_message(1, 2, 3, 4, b"", message_type=0x80, interface_version=5)
    h, p = parse_message(m)
    assert p == b"" and h.message_type == 0x80 and h.interface_version == 5 and h.length == 8

def test_bad_length():
    m = bytearray(build_message(1, 2, 3, 4, b"\xAA\xBB"))
    m[7] = 99
    with pytest.raises(ValueError):
        parse_message(bytes(m))
    with pytest.raises(ValueError):
        parse_message(build_message(1, 2, 3, 4, b"\xAA\xBB")[:-1])

def test_bad_protocol():
    m = bytearray(build_message(1, 2, 3, 4, b""))
    m[12] = 2
    with pytest.raises(ValueError):
        parse_message(bytes(m))

def test_short():
    with pytest.raises(ValueError):
        parse_message(b"\x00" * 10)
