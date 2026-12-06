=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Viết module `someip.py`: dataclass `SomeIpHeader(service_id, method_id, length, client_id, session_id, protocol_version=1, interface_version=1, message_type=0, return_code=0)`. Hàm `serialize_header(h) -> bytes` ra đúng 16 byte big-endian theo thứ tự: service_id (2B), method_id (2B), length (4B), client_id (2B), session_id (2B), protocol_version, interface_version, message_type, return_code (mỗi cái 1B); giá trị vượt phạm vi thì raise ValueError. Hàm `deserialize_header(data) -> SomeIpHeader` đọc 16 byte đầu (bỏ qua byte thừa), thiếu byte thì raise ValueError.

=== ASSISTANT ===
someip.py
[code python 40 dòng đã gửi trước đó: from, SomeIpHeader, serialize_header, deserialize_header — xem bản hiện tại trong "Current code"]


=== USER ===
Thêm `build_message(service_id, method_id, client_id, session_id, payload: bytes, message_type=0, interface_version=1) -> bytes` (length = 8 + len(payload), protocol_version = 1, return_code = 0, header + payload) và `parse_message(data) -> (SomeIpHeader, bytes)`: raise ValueError nếu ngắn hơn 16 byte, nếu trường length khác len(data) - 8, hoặc protocol_version khác 1.

=== ASSISTANT ===
someip.py
```python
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
```


=== USER ===
Thêm `encode_tlv(items: list[tuple[int, bytes]]) -> bytes` và `decode_tlv(data) -> list[tuple[int, bytes]]`. Mỗi phần tử: tag 2 byte big-endian, length 2 byte big-endian, rồi value. Tag ngoài 0..0xFFFF hoặc value dài hơn 0xFFFF thì raise ValueError; khi decode mà dữ liệu bị cụt thì raise ValueError; input rỗng trả về list rỗng.

Relevant code:
File: someip.py
```python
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

```