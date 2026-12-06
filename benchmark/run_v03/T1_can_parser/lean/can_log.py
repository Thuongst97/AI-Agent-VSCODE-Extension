from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable

_LINE_RE = re.compile(
    r"^\(([^()]*)\)\s+(\S+)\s+([0-9A-Fa-f]+)(##?)([0-9A-Fa-f]*)$"
)


@dataclass
class Frame:
    ts: float
    channel: str
    can_id: int
    data: bytes
    is_extended: bool = False
    is_fd: bool = False


def parse_line(line: str) -> Frame | None:
    match = _LINE_RE.match(line.strip())
    if match is None:
        return None
    ts_str, channel, id_str, sep, data_str = match.groups()
    try:
        ts = float(ts_str)
    except ValueError:
        return None
    if not math.isfinite(ts):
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
    is_fd = sep == "##"
    if is_fd:
        if not data_str:
            return None
        data_str = data_str[1:]
        max_len = 128
    else:
        max_len = 16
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


def parse_file(lines: Iterable[str]) -> list[Frame]:
    frames: list[Frame] = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames


def stats(frames: Iterable[Frame]) -> dict:
    groups: dict[int, list[Frame]] = {}
    for frame in frames:
        groups.setdefault(frame.can_id, []).append(frame)
    result: dict[int, dict] = {}
    for can_id, group in groups.items():
        group.sort(key=lambda f: f.ts)
        dlcs = [len(f.data) for f in group]
        if len(group) > 1:
            avg_period_ms = round(
                (group[-1].ts - group[0].ts) * 1000 / (len(group) - 1), 3
            )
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
    if mask is None:
        id_set = set(ids)
        return [f for f in frames if f.can_id in id_set]
    masked = {i & mask for i in ids}
    return [f for f in frames if (f.can_id & mask) in masked]
