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
```python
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
```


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
```


=== USER ===
Task: Add `encode_tlv(items: list[tuple[int, bytes]]) -> bytes` and `decode_tlv(data) -> list[tuple[int, bytes]]` to `someip.py`.
Constraints: Each item is encoded as a 2-byte big-endian tag, a 2-byte big-endian length, then the value.
Expected behavior: A tag outside 0..0xFFFF, or a value longer than 0xFFFF bytes, raises ValueError. Decoding truncated data raises ValueError. Empty input returns an empty list.

Relevant code:
File: someip.py
```python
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

```