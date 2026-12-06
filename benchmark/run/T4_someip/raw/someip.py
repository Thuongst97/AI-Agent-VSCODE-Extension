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


PROTOCOL_VERSION = 1

_TLV_HEADER_STRUCT = struct.Struct(">HH")  # tag (2B) + length (2B)

_TLV_HEADER_SIZE = _TLV_HEADER_STRUCT.size

_TLV_MAX = 0xFFFF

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
