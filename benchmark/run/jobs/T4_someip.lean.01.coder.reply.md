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
