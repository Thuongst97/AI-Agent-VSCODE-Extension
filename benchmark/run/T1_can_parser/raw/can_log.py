"""Parse log định dạng candump: `(1701234567.123456) can0 1A0#DEADBEEF`."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any, Iterable

_HEX_RE = re.compile(r"[0-9A-Fa-f]+")
_MAX_CLASSIC_DLC = 8
_MAX_FD_DLC = 64
_STD_ID_LEN = 3
_EXT_ID_LEN = 8
_MAX_STD_ID = 0x7FF
_MAX_EXT_ID = 0x1FFFFFFF


@dataclass
class Frame:
    ts: float
    channel: str
    can_id: int
    data: bytes
    is_extended: bool = False
    is_fd: bool = False


def _is_hex(s: str) -> bool:
    return _HEX_RE.fullmatch(s) is not None


def _parse_id(id_str: str) -> tuple[int, bool] | None:
    """Trả về (can_id, is_extended) hoặc None nếu ID không hợp lệ.

    - 3 ký tự hex: standard, tối đa 0x7FF.
    - 8 ký tự hex: extended, tối đa 0x1FFFFFFF.
    - Độ dài khác: không hợp lệ.
    """
    if not _is_hex(id_str):
        return None
    can_id = int(id_str, 16)
    if len(id_str) == _STD_ID_LEN:
        return (can_id, False) if can_id <= _MAX_STD_ID else None
    if len(id_str) == _EXT_ID_LEN:
        return (can_id, True) if can_id <= _MAX_EXT_ID else None
    return None


def parse_line(line: str) -> Frame | None:
    """Parse một dòng candump. Trả về None nếu dòng sai định dạng."""
    parts = line.strip().split()
    if len(parts) != 3:
        return None

    ts_part, channel, payload = parts

    # Timestamp: "(1701234567.123456)"
    if len(ts_part) < 3 or ts_part[0] != "(" or ts_part[-1] != ")":
        return None
    try:
        ts = float(ts_part[1:-1])
    except ValueError:
        return None
    if not math.isfinite(ts):
        return None

    # Classic: ID#data   |   CAN FD: ID##<flag><data>
    is_fd = "##" in payload
    sep = "##" if is_fd else "#"
    if payload.count("#") != len(sep):
        return None
    id_str, data_str = payload.split(sep, 1)

    parsed_id = _parse_id(id_str)
    if parsed_id is None:
        return None
    can_id, is_extended = parsed_id

    if is_fd:
        # Bắt buộc có đúng 1 ký tự hex flag (BRS/ESI) trước phần data.
        if not data_str or not _is_hex(data_str[0]):
            return None
        data_str = data_str[1:]
        max_len = _MAX_FD_DLC
    else:
        max_len = _MAX_CLASSIC_DLC

    if data_str:
        if not _is_hex(data_str) or len(data_str) % 2 != 0:
            return None
    if len(data_str) // 2 > max_len:
        return None

    return Frame(
        ts=ts,
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=is_extended,
        is_fd=is_fd,
    )


def parse_file(lines: Iterable[str]) -> list[Frame]:
    """Parse nhiều dòng, bỏ qua dòng lỗi, giữ nguyên thứ tự."""
    frames: list[Frame] = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames


def stats(frames: Iterable[Frame]) -> dict[int, dict[str, Any]]:
    """Thống kê theo can_id.

    Mỗi giá trị: {'count', 'avg_period_ms', 'min_dlc', 'max_dlc'}.
    - avg_period_ms: trung bình khoảng cách giữa các frame liên tiếp cùng ID
      (đã sắp theo timestamp), đơn vị ms, làm tròn 3 chữ số; None nếu chỉ có 1 frame.
    - dlc: số byte data.
    Danh sách rỗng trả về {}.
    """
    by_id: dict[int, list[Frame]] = {}
    for frame in frames:
        by_id.setdefault(frame.can_id, []).append(frame)

    result: dict[int, dict[str, Any]] = {}
    for can_id, group in by_id.items():
        timestamps = sorted(f.ts for f in group)
        dlcs = [len(f.data) for f in group]

        if len(timestamps) > 1:
            gaps = [b - a for a, b in zip(timestamps, timestamps[1:])]
            avg_period_ms: float | None = round(sum(gaps) / len(gaps) * 1000, 3)
        else:
            avg_period_ms = None

        result[can_id] = {
            "count": len(group),
            "avg_period_ms": avg_period_ms,
            "min_dlc": min(dlcs),
            "max_dlc": max(dlcs),
        }
    return result


def filter_by_id(
    frames: Iterable[Frame],
    ids: Iterable[int],
    mask: int | None = None,
) -> list[Frame]:
    """Lọc frame theo can_id.

    - mask is None: giữ frame có can_id nằm trong ids.
    - có mask: giữ frame nếu (can_id & mask) == (id & mask) với một id bất kỳ trong ids.
    Giữ nguyên thứ tự, trả về list mới và không sửa đầu vào.
    """
    if mask is None:
        wanted = frozenset(ids)
        return [f for f in frames if f.can_id in wanted]

    # Tính trước (id & mask) một lần, để mỗi frame chỉ cần tra set.
    wanted_masked = frozenset(i & mask for i in ids)
    return [f for f in frames if (f.can_id & mask) in wanted_masked]
