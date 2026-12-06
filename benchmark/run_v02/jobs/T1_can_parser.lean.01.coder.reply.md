```python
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
    if _HEX_OR_EMPTY_RE.fullmatch(data_str) is None:
        return None
    if len(data_str) % 2 != 0 or len(data_str) > 16:
        return None
    return Frame(
        ts=ts,
        channel=channel,
        can_id=int(id_str, 16),
        data=bytes.fromhex(data_str),
        is_extended=len(id_str) > 3,
    )


def parse_file(lines) -> list[Frame]:
    frames = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames
```
