import pytest
from someip import encode_tlv, decode_tlv

def test_encode():
    assert encode_tlv([(1, b"\xAA"), (0x0203, b"")]) == bytes.fromhex("00010001AA02030000")

def test_roundtrip():
    items = [(0xFFFF, b"x" * 300), (5, b"hello"), (0, b"")]
    assert decode_tlv(encode_tlv(items)) == items

def test_empty():
    assert encode_tlv([]) == b"" and decode_tlv(b"") == []

def test_errors():
    with pytest.raises(ValueError):
        encode_tlv([(0x10000, b"")])
    with pytest.raises(ValueError):
        decode_tlv(bytes.fromhex("000100"))
    with pytest.raises(ValueError):
        decode_tlv(bytes.fromhex("00010005AABB"))
