someip.py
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
```
