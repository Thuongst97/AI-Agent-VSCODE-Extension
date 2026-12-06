=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Viết module Python `can_log.py` để parse log candump. Mỗi dòng có dạng `(1701234567.123456) can0 1A0#DEADBEEF` (timestamp trong ngoặc, tên kênh, CAN ID hex, dấu #, data hex). Cần dataclass `Frame(ts: float, channel: str, can_id: int, data: bytes, is_extended: bool = False, is_fd: bool = False)`, hàm `parse_line(line) -> Frame | None` (bỏ khoảng trắng đầu cuối, chấp nhận hex chữ thường, data có thể rỗng `1A0#`; dòng sai định dạng, timestamp không phải số, ID không phải hex, data số ký tự lẻ hoặc data quá 8 byte thì trả về None), và `parse_file(lines) -> list[Frame]` bỏ qua dòng lỗi, giữ thứ tự.

=== ASSISTANT ===
`can_log.py`
```python
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

_LINE_RE = re.compile(
    r"^\((\d+(?:\.\d+)?)\)\s+(\S+)\s+([0-9A-Fa-f]+)#([0-9A-Fa-f]*)$"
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
    if len(data_str) % 2 or len(data_str) > 16:
        return None
    can_id = int(id_str, 16)
    if can_id > 0x1FFFFFFF:
        return None
    return Frame(
        ts=float(ts_str),
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=len(id_str) > 3,
    )


def parse_file(lines: Iterable[str]) -> list[Frame]:
    frames = []
    for line in lines:
        frame = parse_line(line)
        if frame is not None:
            frames.append(frame)
    return frames
```


=== USER ===
Thêm hàm `stats(frames) -> dict` trả về dict theo can_id, mỗi giá trị là `{'count', 'avg_period_ms', 'min_dlc', 'max_dlc'}`. avg_period_ms là trung bình khoảng cách giữa các frame liên tiếp cùng ID (sắp theo timestamp), đơn vị ms, làm tròn 3 chữ số, None nếu chỉ có 1 frame. dlc là số byte data. Danh sách rỗng trả về {}.

=== ASSISTANT ===
`can_log.py`
```python
from collections import defaultdict
```

`can_log.py`
```python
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
```


=== USER ===
Hỗ trợ thêm CAN FD và extended ID. CAN FD có dạng `1A0##1DEADBEEF`: sau `##` là 1 ký tự hex flag rồi mới đến data, data tối đa 64 byte, đặt is_fd=True; thiếu ký tự flag thì không hợp lệ. ID 3 ký tự hex là standard (tối đa 0x7FF), ID 8 ký tự hex là extended (tối đa 0x1FFFFFFF, is_extended=True); ID độ dài khác hoặc vượt giới hạn thì trả về None.

=== ASSISTANT ===
`can_log.py`
```python
_LINE_RE = re.compile(
    r"^\((\d+(?:\.\d+)?)\)\s+(\S+)\s+([0-9A-Fa-f]+)"
    r"(?:##([0-9A-Fa-f])([0-9A-Fa-f]*)|#([0-9A-Fa-f]*))$"
)
```

`can_log.py`
```python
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
```


=== USER ===
Task: Add `filter_by_id(frames, ids, mask=None) -> list[Frame]` to `can_log.py`.
Constraints: `ids` can be a list or a set. Keep order. Do not modify the input list.
Expected behavior: With no mask, keep frames whose can_id is in ids. With a mask, keep a frame if `(can_id & mask) == (id & mask)` for any id in ids.

Relevant code:
File: can_log.py
```python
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

```