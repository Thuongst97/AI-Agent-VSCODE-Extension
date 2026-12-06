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
