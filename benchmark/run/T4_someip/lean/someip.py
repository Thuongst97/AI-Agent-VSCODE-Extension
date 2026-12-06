import struct
from dataclasses import dataclass

_FMT = ">HHIHHBBBB"
_HEADER_SIZE = 16


@dataclass
class SomeIpHeader:
    service_id: int
    method_id: int
    length: int
    client_id: int
    session_id: int
    protocol_version: int = 1
    interface_version: int = 1
    message_type: int = 0
    return_code: int = 0


def serialize_header(h: SomeIpHeader) -> bytes:
    try:
        return struct.pack(
            _FMT,
            h.service_id,
            h.method_id,
            h.length,
            h.client_id,
            h.session_id,
            h.protocol_version,
            h.interface_version,
            h.message_type,
            h.return_code,
        )
    except (struct.error, TypeError) as e:
        raise ValueError(str(e)) from e


def deserialize_header(data: bytes) -> SomeIpHeader:
    if len(data) < _HEADER_SIZE:
        raise ValueError("need at least 16 bytes")
    return SomeIpHeader(*struct.unpack(_FMT, bytes(data[:_HEADER_SIZE])))


def build_message(
    service_id: int,
    method_id: int,
    client_id: int,
    session_id: int,
    payload: bytes,
    message_type: int = 0,
    interface_version: int = 1,
) -> bytes:
    h = SomeIpHeader(
        service_id=service_id,
        method_id=method_id,
        length=8 + len(payload),
        client_id=client_id,
        session_id=session_id,
        protocol_version=1,
        interface_version=interface_version,
        message_type=message_type,
        return_code=0,
    )
    return serialize_header(h) + bytes(payload)


def parse_message(data: bytes) -> tuple[SomeIpHeader, bytes]:
    h = deserialize_header(data)
    if h.length != len(data) - 8:
        raise ValueError("length field does not match data size")
    if h.protocol_version != 1:
        raise ValueError("unsupported protocol_version")
    return h, bytes(data[_HEADER_SIZE:])


def encode_tlv(items: list[tuple[int, bytes]]) -> bytes:
    out = bytearray()
    for tag, value in items:
        if not 0 <= tag <= 0xFFFF:
            raise ValueError("tag out of range")
        if len(value) > 0xFFFF:
            raise ValueError("value too long")
        out += struct.pack(">HH", tag, len(value))
        out += bytes(value)
    return bytes(out)


def decode_tlv(data: bytes) -> list[tuple[int, bytes]]:
    data = bytes(data)
    items = []
    pos = 0
    while pos < len(data):
        if len(data) - pos < 4:
            raise ValueError("truncated TLV header")
        tag, length = struct.unpack_from(">HH", data, pos)
        pos += 4
        if len(data) - pos < length:
            raise ValueError("truncated TLV value")
        items.append((tag, data[pos:pos + length]))
        pos += length
    return items
