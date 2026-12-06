```python
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable

_LINE_RE = re.compile(
    r"^\(([^()]*)\)\s+(\S+)\s+([0-9A-Fa-f]+)#([0-9A-Fa-f]*)$"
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
    ts_str, channel, id_str, data_str = match.groups()
    try:
        ts = float(ts_str)
    except ValueError:
        return None
    if not math.isfinite(ts):
        return None
    if len(data_str) % 2 != 0 or len(data_str) > 16:
        return None
    can_id = int(id_str, 16)
    if can_id > 0x1FFFFFFF:
        return None
    return Frame(
        ts=ts,
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=len(id_str) > 3,
    )


def parse_file(lines: Iterable[str]) -> list[Frame]:
    frames: list[Frame] = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames
```
