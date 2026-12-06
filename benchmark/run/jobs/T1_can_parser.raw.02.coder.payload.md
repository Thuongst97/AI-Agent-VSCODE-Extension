=== SYSTEM ===
You are GitHub Copilot, an AI programming assistant in VS Code. Help the user with their code.

=== USER ===
Viết module Python `can_log.py` để parse log candump. Mỗi dòng có dạng `(1701234567.123456) can0 1A0#DEADBEEF` (timestamp trong ngoặc, tên kênh, CAN ID hex, dấu #, data hex). Cần dataclass `Frame(ts: float, channel: str, can_id: int, data: bytes, is_extended: bool = False, is_fd: bool = False)`, hàm `parse_line(line) -> Frame | None` (bỏ khoảng trắng đầu cuối, chấp nhận hex chữ thường, data có thể rỗng `1A0#`; dòng sai định dạng, timestamp không phải số, ID không phải hex, data số ký tự lẻ hoặc data quá 8 byte thì trả về None), và `parse_file(lines) -> list[Frame]` bỏ qua dòng lỗi, giữ thứ tự.

=== ASSISTANT ===
Dưới đây là module `can_log.py`:

```python
"""Parse log định dạng candump: `(1701234567.123456) can0 1A0#DEADBEEF`."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable

_HEX_RE = re.compile(r"[0-9A-Fa-f]+")
_MAX_CLASSIC_DLC = 8
_MAX_FD_DLC = 64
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

    # CAN ID # data  (hoặc ID ## flags+data cho CAN FD)
    is_fd = "##" in payload
    sep = "##" if is_fd else "#"
    if payload.count("#") != len(sep):
        return None
    id_str, data_str = payload.split(sep, 1)

    if not _is_hex(id_str):
        return None
    can_id = int(id_str, 16)

    is_extended = len(id_str) > 3 or can_id > _MAX_STD_ID
    if can_id > _MAX_EXT_ID:
        return None

    if is_fd:
        # Ký tự đầu của phần data là nibble flags (BRS/ESI), phần còn lại là payload.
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
```

Ví dụ sử dụng:

```python
from can_log import parse_line, parse_file

parse_line("(1701234567.123456) can0 1A0#DEADBEEF")
# Frame(ts=1701234567.123456, channel='can0', can_id=416,
#       data=b'\xde\xad\xbe\xef', is_extended=False, is_fd=False)

parse_line("  (1.5) can1 1a0#  ")   # None (khoảng trắng giữa ID# và data -> sai định dạng)
parse_line("(1.5) can1 1a0#")       # Frame(..., data=b'')
parse_line("(1.5) can1 1A0#ABC")    # None (số ký tự data lẻ)
parse_line("(1.5) can1 1A0#001122334455667788")  # None (quá 8 byte)
parse_line("(abc) can0 1A0#00")     # None (timestamp không phải số)
parse_line("(1.5) can0 XYZ#00")     # None (ID không phải hex)

with open("candump.log") as f:
    frames = parse_file(f)
```

Một số ghi chú:

- **Khoảng trắng**: dòng được `strip()` và tách bằng `split()`, nên dòng phải có đúng 3 trường (timestamp, kênh, `ID#data`).
- **Hex**: dùng regex `[0-9A-Fa-f]+` thay vì chỉ dựa vào `int(..., 16)`, vì `int()` còn chấp nhận `0x`, dấu `+/-`, dấu `_`... Cách này chặt hơn và chấp nhận cả chữ thường.
- **Extended ID**: ID dài hơn 3 ký tự hex (ví dụ `12345678`) hoặc lớn hơn `0x7FF` được đánh dấu `is_extended=True`; ID vượt quá `0x1FFFFFFF` bị loại.
- **Timestamp**: loại các giá trị `nan` / `inf` mà `float()` vẫn chấp nhận.
- **CAN FD** (mở rộng thêm, vì dataclass có `is_fd`): dạng `123##1AABBCC...` với ký tự sau `##` là nibble flags, data tối đa 64 byte. Với dạng `#` thông thường, data vượt 8 byte trả về `None` như bạn yêu cầu. Nếu không cần FD, bạn có thể bỏ nhánh `is_fd` để module chỉ nhận một dấu `#`.


=== USER ===
Thêm hàm `stats(frames) -> dict` trả về dict theo can_id, mỗi giá trị là `{'count', 'avg_period_ms', 'min_dlc', 'max_dlc'}`. avg_period_ms là trung bình khoảng cách giữa các frame liên tiếp cùng ID (sắp theo timestamp), đơn vị ms, làm tròn 3 chữ số, None nếu chỉ có 1 frame. dlc là số byte data. Danh sách rỗng trả về {}.

Current file `can_log.py`:
```python
"""Parse log định dạng candump: `(1701234567.123456) can0 1A0#DEADBEEF`."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable

_HEX_RE = re.compile(r"[0-9A-Fa-f]+")
_MAX_CLASSIC_DLC = 8
_MAX_FD_DLC = 64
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

    # CAN ID # data  (hoặc ID ## flags+data cho CAN FD)
    is_fd = "##" in payload
    sep = "##" if is_fd else "#"
    if payload.count("#") != len(sep):
        return None
    id_str, data_str = payload.split(sep, 1)

    if not _is_hex(id_str):
        return None
    can_id = int(id_str, 16)

    is_extended = len(id_str) > 3 or can_id > _MAX_STD_ID
    if can_id > _MAX_EXT_ID:
        return None

    if is_fd:
        # Ký tự đầu của phần data là nibble flags (BRS/ESI), phần còn lại là payload.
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

```