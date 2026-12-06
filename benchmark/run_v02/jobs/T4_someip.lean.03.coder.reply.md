someip.py
```python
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
```
