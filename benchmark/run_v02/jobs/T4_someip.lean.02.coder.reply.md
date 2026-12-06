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
