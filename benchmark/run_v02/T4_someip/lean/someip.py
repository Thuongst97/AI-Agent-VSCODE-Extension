import struct
from dataclasses import dataclass, fields

_FORMAT = ">HHIHHBBBB"
_HEADER_SIZE = struct.calcsize(_FORMAT)
_LIMITS = {
    "service_id": 0xFFFF,
    "method_id": 0xFFFF,
    "length": 0xFFFFFFFF,
    "client_id": 0xFFFF,
    "session_id": 0xFFFF,
    "protocol_version": 0xFF,
    "interface_version": 0xFF,
    "message_type": 0xFF,
    "return_code": 0xFF,
}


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
    values = []
    for f in fields(h):
        value = getattr(h, f.name)
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{f.name} must be an int, got {value!r}")
        if not 0 <= value <= _LIMITS[f.name]:
            raise ValueError(f"{f.name} out of range: {value}")
        values.append(value)
    return struct.pack(_FORMAT, *values)


def deserialize_header(data: bytes) -> SomeIpHeader:
    if len(data) < _HEADER_SIZE:
        raise ValueError(f"need at least {_HEADER_SIZE} bytes, got {len(data)}")
    return SomeIpHeader(*struct.unpack(_FORMAT, bytes(data[:_HEADER_SIZE])))


def build_message(
    service_id: int,
    method_id: int,
    client_id: int,
    session_id: int,
    payload: bytes,
    message_type: int = 0,
    interface_version: int = 1,
) -> bytes:
    header = SomeIpHeader(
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
    return serialize_header(header) + bytes(payload)


def parse_message(data: bytes) -> tuple[SomeIpHeader, bytes]:
    if len(data) < _HEADER_SIZE:
        raise ValueError(f"need at least {_HEADER_SIZE} bytes, got {len(data)}")
    header = deserialize_header(data)
    if header.length != len(data) - 8:
        raise ValueError(f"length mismatch: header {header.length}, actual {len(data) - 8}")
    if header.protocol_version != 1:
        raise ValueError(f"unsupported protocol_version: {header.protocol_version}")
    return header, bytes(data[_HEADER_SIZE:])


def encode_tlv(items: list[tuple[int, bytes]]) -> bytes:
    out = bytearray()
    for tag, value in items:
        if not isinstance(tag, int) or isinstance(tag, bool) or not 0 <= tag <= 0xFFFF:
            raise ValueError(f"tag out of range: {tag!r}")
        value = bytes(value)
        if len(value) > 0xFFFF:
            raise ValueError(f"value too long: {len(value)}")
        out += struct.pack(">HH", tag, len(value)) + value
    return bytes(out)


def decode_tlv(data: bytes) -> list[tuple[int, bytes]]:
    data = bytes(data)
    items = []
    pos = 0
    while pos < len(data):
        if len(data) - pos < 4:
            raise ValueError(f"truncated TLV header at offset {pos}")
        tag, length = struct.unpack_from(">HH", data, pos)
        pos += 4
        if len(data) - pos < length:
            raise ValueError(f"truncated TLV value at offset {pos}")
        items.append((tag, data[pos:pos + length]))
        pos += length
    return items
