Thêm hai hàm sau vào cuối `someip.py` (không cần đổi phần đã có):

```python
PROTOCOL_VERSION = 1


def build_message(
    service_id: int,
    method_id: int,
    client_id: int,
    session_id: int,
    payload: bytes,
    message_type: int = 0,
    interface_version: int = 1,
) -> bytes:
    """Tạo message SOME/IP hoàn chỉnh = header (16 byte) + payload.

    length = 8 + len(payload) (tính từ client_id đến hết payload),
    protocol_version = 1, return_code = 0.

    Raises:
        ValueError: nếu có trường nằm ngoài phạm vi (kể cả length quá lớn).
    """
    payload = bytes(payload)
    header = SomeIpHeader(
        service_id=service_id,
        method_id=method_id,
        length=8 + len(payload),
        client_id=client_id,
        session_id=session_id,
        protocol_version=PROTOCOL_VERSION,
        interface_version=interface_version,
        message_type=message_type,
        return_code=0,
    )
    return serialize_header(header) + payload


def parse_message(data: bytes) -> tuple[SomeIpHeader, bytes]:
    """Tách message thành (header, payload).

    Raises:
        ValueError: nếu `data` ngắn hơn 16 byte, trường length khác
            len(data) - 8, hoặc protocol_version khác 1.
    """
    header = deserialize_header(data)  # ValueError nếu < 16 byte
    expected_length = len(data) - 8
    if header.length != expected_length:
        raise ValueError(
            f"length={header.length} không khớp, mong đợi {expected_length} "
            f"(len(data) - 8)"
        )
    if header.protocol_version != PROTOCOL_VERSION:
        raise ValueError(
            f"protocol_version={header.protocol_version}, mong đợi {PROTOCOL_VERSION}"
        )
    return header, bytes(data[HEADER_SIZE:])
```

Ví dụ nhanh:

```python
msg = build_message(0x1234, 0x0001, 0x0010, 0x0002, b"hello")
assert len(msg) == 16 + 5
h, payload = parse_message(msg)
assert h.length == 8 + 5 and payload == b"hello"

# Lỗi (đều là ValueError):
# parse_message(msg[:15])           # ngắn hơn 16 byte
# parse_message(msg + b"x")         # length không khớp len(data) - 8
# parse_message(msg[:6] + ...)      # protocol_version != 1
```

Lưu ý:
- `build_message` đi qua `serialize_header` nên giá trị ngoài phạm vi (ví dụ `session_id=0x10000`) tự động ném `ValueError`.
- Vì `length = 8 + len(payload)` và message dài `16 + len(payload)`, nên `length == len(data) - 8` luôn đúng với message do `build_message` tạo ra (round-trip khớp).
- Thứ tự kiểm tra trong `parse_message` là: độ dài tối thiểu, rồi `length`, rồi `protocol_version`, đúng như thứ tự bạn liệt kê.
- Payload trả về là `bytes` (kể cả khi `data` là `bytearray` hoặc `memoryview`).
