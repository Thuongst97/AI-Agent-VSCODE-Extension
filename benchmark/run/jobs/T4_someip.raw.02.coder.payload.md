=== SYSTEM ===
You are GitHub Copilot, an AI programming assistant in VS Code. Help the user with their code.

=== USER ===
Viết module `someip.py`: dataclass `SomeIpHeader(service_id, method_id, length, client_id, session_id, protocol_version=1, interface_version=1, message_type=0, return_code=0)`. Hàm `serialize_header(h) -> bytes` ra đúng 16 byte big-endian theo thứ tự: service_id (2B), method_id (2B), length (4B), client_id (2B), session_id (2B), protocol_version, interface_version, message_type, return_code (mỗi cái 1B); giá trị vượt phạm vi thì raise ValueError. Hàm `deserialize_header(data) -> SomeIpHeader` đọc 16 byte đầu (bỏ qua byte thừa), thiếu byte thì raise ValueError.

=== ASSISTANT ===
Đây là module `someip.py`:

```python
"""SOME/IP header: serialize / deserialize (16 byte, big-endian)."""

from __future__ import annotations

import struct
from dataclasses import dataclass

HEADER_SIZE = 16
_HEADER_STRUCT = struct.Struct(">HHIHHBBBB")  # 2+2+4+2+2+1+1+1+1 = 16 byte

# (tên trường, giá trị tối đa)
_FIELD_LIMITS = (
    ("service_id", 0xFFFF),
    ("method_id", 0xFFFF),
    ("length", 0xFFFFFFFF),
    ("client_id", 0xFFFF),
    ("session_id", 0xFFFF),
    ("protocol_version", 0xFF),
    ("interface_version", 0xFF),
    ("message_type", 0xFF),
    ("return_code", 0xFF),
)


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
    """Đóng gói header thành đúng 16 byte big-endian.

    Raises:
        ValueError: nếu có trường không phải số nguyên hoặc nằm ngoài phạm vi.
    """
    values = []
    for name, max_value in _FIELD_LIMITS:
        value = getattr(h, name)
        # bool là subclass của int nên loại ra cho chặt chẽ
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} phải là số nguyên, nhận được {value!r}")
        if not 0 <= value <= max_value:
            raise ValueError(
                f"{name}={value} vượt phạm vi cho phép (0..{max_value})"
            )
        values.append(value)
    return _HEADER_STRUCT.pack(*values)


def deserialize_header(data: bytes) -> SomeIpHeader:
    """Đọc 16 byte đầu của `data` thành SomeIpHeader (byte thừa bị bỏ qua).

    Raises:
        ValueError: nếu `data` ngắn hơn 16 byte.
    """
    if len(data) < HEADER_SIZE:
        raise ValueError(
            f"Cần ít nhất {HEADER_SIZE} byte, chỉ có {len(data)} byte"
        )
    fields = _HEADER_STRUCT.unpack_from(data, 0)
    return SomeIpHeader(*fields)
```

Ví dụ nhanh:

```python
h = SomeIpHeader(service_id=0x1234, method_id=0x0001, length=8,
                 client_id=0x0010, session_id=0x0002)
raw = serialize_header(h)
assert len(raw) == 16
assert deserialize_header(raw + b"payload") == h

# Lỗi:
# serialize_header(SomeIpHeader(0x10000, 1, 8, 0, 0))  -> ValueError
# deserialize_header(b"\x00" * 15)                      -> ValueError
```

Một số điểm cần lưu ý:
- Dùng `struct.Struct(">HHIHHBBBB")` nên kích thước luôn đúng 16 byte và đúng thứ tự trường.
- Kiểm tra phạm vi thủ công để luôn ném `ValueError` (nếu để `struct.pack` tự báo thì sẽ ra `struct.error`).
- `deserialize_header` nhận cả `bytes`, `bytearray` và `memoryview`, và chỉ đọc 16 byte đầu.


=== USER ===
Thêm `build_message(service_id, method_id, client_id, session_id, payload: bytes, message_type=0, interface_version=1) -> bytes` (length = 8 + len(payload), protocol_version = 1, return_code = 0, header + payload) và `parse_message(data) -> (SomeIpHeader, bytes)`: raise ValueError nếu ngắn hơn 16 byte, nếu trường length khác len(data) - 8, hoặc protocol_version khác 1.

Current file `someip.py`:
```python
"""SOME/IP header: serialize / deserialize (16 byte, big-endian)."""

from __future__ import annotations

import struct
from dataclasses import dataclass

HEADER_SIZE = 16
_HEADER_STRUCT = struct.Struct(">HHIHHBBBB")  # 2+2+4+2+2+1+1+1+1 = 16 byte

# (tên trường, giá trị tối đa)
_FIELD_LIMITS = (
    ("service_id", 0xFFFF),
    ("method_id", 0xFFFF),
    ("length", 0xFFFFFFFF),
    ("client_id", 0xFFFF),
    ("session_id", 0xFFFF),
    ("protocol_version", 0xFF),
    ("interface_version", 0xFF),
    ("message_type", 0xFF),
    ("return_code", 0xFF),
)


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
    """Đóng gói header thành đúng 16 byte big-endian.

    Raises:
        ValueError: nếu có trường không phải số nguyên hoặc nằm ngoài phạm vi.
    """
    values = []
    for name, max_value in _FIELD_LIMITS:
        value = getattr(h, name)
        # bool là subclass của int nên loại ra cho chặt chẽ
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} phải là số nguyên, nhận được {value!r}")
        if not 0 <= value <= max_value:
            raise ValueError(
                f"{name}={value} vượt phạm vi cho phép (0..{max_value})"
            )
        values.append(value)
    return _HEADER_STRUCT.pack(*values)


def deserialize_header(data: bytes) -> SomeIpHeader:
    """Đọc 16 byte đầu của `data` thành SomeIpHeader (byte thừa bị bỏ qua).

    Raises:
        ValueError: nếu `data` ngắn hơn 16 byte.
    """
    if len(data) < HEADER_SIZE:
        raise ValueError(
            f"Cần ít nhất {HEADER_SIZE} byte, chỉ có {len(data)} byte"
        )
    fields = _HEADER_STRUCT.unpack_from(data, 0)
    return SomeIpHeader(*fields)

```