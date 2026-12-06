from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable
from collections import defaultdict

_LINE_RE = re.compile(
    r"^\((\d+(?:\.\d+)?)\)\s+(\S+)\s+([0-9A-Fa-f]+)"
    r"(?:##([0-9A-Fa-f])([0-9A-Fa-f]*)|#([0-9A-Fa-f]*))$"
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
    ts_str, channel, id_str, fd_flag, fd_data, classic_data = match.groups()
    is_fd = fd_flag is not None
    data_str = fd_data if is_fd else classic_data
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
    max_bytes = 64 if is_fd else 8
    if len(data_str) % 2 or len(data_str) > max_bytes * 2:
        return None
    return Frame(
        ts=float(ts_str),
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=is_extended,
        is_fd=is_fd,
    )


def parse_file(lines: Iterable[str]) -> list[Frame]:
    frames = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames


def stats(frames: Iterable[Frame]) -> dict:
    groups: dict[int, list[Frame]] = defaultdict(list)
    for frame in frames:
        groups[frame.can_id].append(frame)
    result = {}
    for can_id, group in groups.items():
        group.sort(key=lambda f: f.ts)
        count = len(group)
        avg_period_ms = None
        if count > 1:
            avg_period_ms = round((group[-1].ts - group[0].ts) / (count - 1) * 1000, 3)
        dlcs = [len(f.data) for f in group]
        result[can_id] = {
            "count": count,
            "avg_period_ms": avg_period_ms,
            "min_dlc": min(dlcs),
            "max_dlc": max(dlcs),
        }
    return result


def filter_by_id(frames: Iterable[Frame], ids: Iterable[int], mask: int | None = None) -> list[Frame]:
    id_list = list(ids)
    if mask is None:
        id_set = set(id_list)
        return [f for f in frames if f.can_id in id_set]
    masked = {i & mask for i in id_list}
    return [f for f in frames if (f.can_id & mask) in masked]
