import pytest
from someip import SomeIpHeader, serialize_header, deserialize_header

H = SomeIpHeader(service_id=0x1234, method_id=0x8001, length=8, client_id=0x0001, session_id=0x0002)

def test_serialize():
    assert serialize_header(H) == bytes.fromhex("1234800100000008000100020101" "0000")

def test_roundtrip():
    assert deserialize_header(serialize_header(H)) == H
    h2 = SomeIpHeader(0xFFFF, 0x0001, 100, 0xABCD, 0xFFFF, 1, 3, 0x80, 0x01)
    assert deserialize_header(serialize_header(h2)) == h2

def test_extra_bytes_ignored():
    assert deserialize_header(serialize_header(H) + b"\x00\x01") == H

def test_short():
    with pytest.raises(ValueError):
        deserialize_header(b"\x00" * 15)

def test_range():
    with pytest.raises(ValueError):
        serialize_header(SomeIpHeader(0x10000, 1, 8, 1, 1))
    with pytest.raises(ValueError):
        serialize_header(SomeIpHeader(1, 1, 8, 1, 1, message_type=256))
