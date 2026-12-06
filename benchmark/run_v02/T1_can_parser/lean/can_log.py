import math
import re
from dataclasses import dataclass

_LINE_RE = re.compile(r"\(([^()\s]*)\)\s+(\S+)\s+([^#\s]*)#(\S*)")
_HEX_RE = re.compile(r"[0-9A-Fa-f]+")
_HEX_OR_EMPTY_RE = re.compile(r"[0-9A-Fa-f]*")


@dataclass
class Frame:
    ts: float
    channel: str
    can_id: int
    data: bytes
    is_extended: bool = False
    is_fd: bool = False


def parse_line(line) -> Frame | None:
    match = _LINE_RE.fullmatch(line.strip())
    if match is None:
        return None
    ts_str, channel, id_str, data_str = match.groups()
    try:
        ts = float(ts_str)
    except ValueError:
        return None
    if not math.isfinite(ts):
        return None
    if _HEX_RE.fullmatch(id_str) is None:
        return None
    if len(id_str) == 3:
        is_extended = False
        max_id = 0x7FF
    elif len(id_str) == 8:
        is_extended = True
        max_id = 0x1FFFFFFF
    else:
        return None
    can_id = int(id_str, 16)
    if can_id > max_id:
        return None
    is_fd = data_str.startswith("#")
    if is_fd:
        flag_and_data = data_str[1:]
        if _HEX_RE.fullmatch(flag_and_data) is None:
            return None
        data_str = flag_and_data[1:]
        max_len = 128
    else:
        max_len = 16
    if _HEX_OR_EMPTY_RE.fullmatch(data_str) is None:
        return None
    if len(data_str) % 2 != 0 or len(data_str) > max_len:
        return None
    return Frame(
        ts=ts,
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=is_extended,
        is_fd=is_fd,
    )


def parse_file(lines) -> list[Frame]:
    frames = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames


def stats(frames) -> dict:
    grouped = {}
    for frame in frames:
        grouped.setdefault(frame.can_id, []).append(frame)
    result = {}
    for can_id, items in grouped.items():
        timestamps = sorted(f.ts for f in items)
        dlcs = [len(f.data) for f in items]
        if len(timestamps) > 1:
            avg_period_ms = round(
                (timestamps[-1] - timestamps[0]) / (len(timestamps) - 1) * 1000, 3
            )
        else:
            avg_period_ms = None
        result[can_id] = {
            "count": len(items),
            "avg_period_ms": avg_period_ms,
            "min_dlc": min(dlcs),
            "max_dlc": max(dlcs),
        }
    return result


def filter_by_id(frames, ids, mask=None) -> list[Frame]:
    if mask is None:
        wanted = frozenset(ids)
        return [f for f in frames if f.can_id in wanted]
    masked = frozenset(i & mask for i in ids)
    return [f for f in frames if (f.can_id & mask) in masked]
