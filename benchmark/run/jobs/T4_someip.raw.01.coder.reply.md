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
