Thêm hai hàm sau vào cuối `someip.py` (không cần đổi phần đã có):

```python
_TLV_HEADER_STRUCT = struct.Struct(">HH")  # tag (2B) + length (2B)
_TLV_HEADER_SIZE = _TLV_HEADER_STRUCT.size
_TLV_MAX = 0xFFFF


def encode_tlv(items: list[tuple[int, bytes]]) -> bytes:
    """Mã hóa danh sách (tag, value) thành chuỗi TLV.

    Mỗi phần tử: tag 2 byte big-endian, length 2 byte big-endian, rồi value.

    Raises:
        ValueError: nếu tag không phải số nguyên trong 0..0xFFFF, hoặc
            value dài hơn 0xFFFF byte.
    """
    out = bytearray()
    for tag, value in items:
        # bool là subclass của int nên loại ra cho chặt chẽ
        if not isinstance(tag, int) or isinstance(tag, bool):
            raise ValueError(f"tag phải là số nguyên, nhận được {tag!r}")
        if not 0 <= tag <= _TLV_MAX:
            raise ValueError(f"tag={tag} vượt phạm vi cho phép (0..{_TLV_MAX})")
        value = bytes(value)
        if len(value) > _TLV_MAX:
            raise ValueError(
                f"value của tag {tag} dài {len(value)} byte, tối đa {_TLV_MAX}"
            )
        out += _TLV_HEADER_STRUCT.pack(tag, len(value))
        out += value
    return bytes(out)


def decode_tlv(data: bytes) -> list[tuple[int, bytes]]:
    """Giải mã chuỗi TLV thành danh sách (tag, value). Input rỗng -> [].

    Raises:
        ValueError: nếu dữ liệu bị cụt (thiếu byte cho phần tag/length
            hoặc value ngắn hơn length khai báo).
    """
    items: list[tuple[int, bytes]] = []
    pos = 0
    end = len(data)
    while pos < end:
        if end - pos < _TLV_HEADER_SIZE:
            raise ValueError(
                f"Dữ liệu bị cụt tại offset {pos}: cần {_TLV_HEADER_SIZE} byte "
                f"cho tag/length, chỉ còn {end - pos} byte"
            )
        tag, length = _TLV_HEADER_STRUCT.unpack_from(data, pos)
        pos += _TLV_HEADER_SIZE
        if end - pos < length:
            raise ValueError(
                f"Dữ liệu bị cụt: tag {tag} khai báo {length} byte, "
                f"chỉ còn {end - pos} byte"
            )
        items.append((tag, bytes(data[pos:pos + length])))
        pos += length
    return items
```

Ví dụ nhanh:

```python
items = [(0x0001, b"abc"), (0x00FF, b""), (0xFFFF, b"\x01\x02")]
raw = encode_tlv(items)
assert raw == b"\x00\x01\x00\x03abc" b"\x00\xff\x00\x00" b"\xff\xff\x00\x02\x01\x02"
assert decode_tlv(raw) == items
assert encode_tlv([]) == b"" and decode_tlv(b"") == []

# Lỗi (đều là ValueError):
# encode_tlv([(0x10000, b"")])          # tag ngoài phạm vi
# encode_tlv([(-1, b"")])               # tag âm
# encode_tlv([(1, b"x" * 0x10000)])     # value dài hơn 0xFFFF
# decode_tlv(b"\x00\x01\x00")           # thiếu byte của tag/length
# decode_tlv(b"\x00\x01\x00\x05abc")    # value ngắn hơn length khai báo
```

Lưu ý:
- Value dài đúng `0xFFFF` byte vẫn hợp lệ; chỉ dài hơn mới bị từ chối.
- Phần tử có value rỗng (length = 0) được hỗ trợ và round-trip đúng.
- Kiểm tra phạm vi thủ công để luôn ném `ValueError` thay vì `struct.error`.
- `decode_tlv` nhận cả `bytes`, `bytearray` và `memoryview`; value trả về luôn là `bytes`. Không có byte thừa nào bị bỏ qua: mọi byte phải thuộc về một phần tử TLV hoàn chỉnh, nếu không sẽ là dữ liệu cụt.
