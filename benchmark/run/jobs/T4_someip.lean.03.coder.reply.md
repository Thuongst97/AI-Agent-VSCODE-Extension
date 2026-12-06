someip.py

```python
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
```
