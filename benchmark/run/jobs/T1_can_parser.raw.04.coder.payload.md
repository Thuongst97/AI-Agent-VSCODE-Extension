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

=== ASSISTANT ===
Mình thêm hàm `stats` vào cuối `can_log.py`, và cập nhật import (thêm `Any`). Phần còn lại của file giữ nguyên.

Import ở đầu file:

```python
from typing import Any, Iterable
```

Hàm mới (đặt sau `parse_file`):

```python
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
```

Ví dụ:

```python
from can_log import parse_file, stats

lines = [
    "(100.000) can0 1A0#DEADBEEF",
    "(100.010) can0 1A0#DEAD",
    "(100.030) can0 1A0#",
    "(100.005) can0 2B0#00",
]
print(stats(parse_file(lines)))
# {
#   416: {'count': 3, 'avg_period_ms': 15.0, 'min_dlc': 0, 'max_dlc': 4},
#   688: {'count': 1, 'avg_period_ms': None, 'min_dlc': 1, 'max_dlc': 1},
# }

print(stats([]))  # {}
```

Ghi chú:

- **Sắp theo timestamp**: timestamp của từng ID được sắp xếp trước khi tính khoảng cách, nên log không đúng thứ tự thời gian (ví dụ trộn nhiều kênh) vẫn cho kết quả đúng.
- **Khoảng cách trùng timestamp**: hai frame cùng ID và cùng timestamp cho khoảng cách 0 ms và vẫn được tính vào trung bình.
- **Làm tròn**: chỉ làm tròn ở bước cuối (`round(..., 3)`), không làm tròn từng khoảng cách, để tránh sai số tích lũy.
- **Khóa dict**: là `can_id` dạng `int`, theo thứ tự xuất hiện đầu tiên trong danh sách. Frame standard và extended có cùng giá trị ID số được gộp chung; nếu bạn muốn tách riêng, đổi khóa thành `(can_id, is_extended)`.
- **Kiểu đầu vào**: `stats` nhận mọi iterable của `Frame`, nên truyền thẳng kết quả của `parse_file` hoặc một generator đều được.


=== USER ===
Hỗ trợ thêm CAN FD và extended ID. CAN FD có dạng `1A0##1DEADBEEF`: sau `##` là 1 ký tự hex flag rồi mới đến data, data tối đa 64 byte, đặt is_fd=True; thiếu ký tự flag thì không hợp lệ. ID 3 ký tự hex là standard (tối đa 0x7FF), ID 8 ký tự hex là extended (tối đa 0x1FFFFFFF, is_extended=True); ID độ dài khác hoặc vượt giới hạn thì trả về None.

=== ASSISTANT ===
Mình cập nhật `parse_line` để hỗ trợ CAN FD và extended ID theo đúng quy tắc bạn nêu. Mình cũng gộp hai dòng `import` bị trùng trong file hiện tại thành một dòng. `Frame`, `parse_file` và `stats` giữ nguyên, nên dưới đây là toàn bộ `can_log.py`:

```python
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
```

Ví dụ:

```python
from can_log import parse_line

parse_line("(1.0) can0 1A0#DEADBEEF")
# Frame(ts=1.0, channel='can0', can_id=416, data=b'\xde\xad\xbe\xef', is_extended=False, is_fd=False)

parse_line("(1.0) can0 1A0##1DEADBEEF")
# Frame(..., can_id=416, data=b'\xde\xad\xbe\xef', is_extended=False, is_fd=True)   # flag = '1'

parse_line("(1.0) can0 12345678#AABB")
# Frame(..., can_id=0x12345678, data=b'\xaa\xbb', is_extended=True, is_fd=False)

parse_line("(1.0) can0 12345678##0AABB")
# Frame(..., can_id=0x12345678, data=b'\xaa\xbb', is_extended=True, is_fd=True)

parse_line("(1.0) can0 1A0##")         # None (thiếu ký tự flag)
parse_line("(1.0) can0 1A0##1")        # Frame(..., data=b'', is_fd=True)  (có flag, data rỗng)
parse_line("(1.0) can0 800#00")        # None (standard vượt 0x7FF)
parse_line("(1.0) can0 FFFFFFFF#00")   # None (extended vượt 0x1FFFFFFF)
parse_line("(1.0) can0 1A#00")         # None (ID 2 ký tự)
parse_line("(1.0) can0 1A0B#00")       # None (ID 4 ký tự)
parse_line("(1.0) can0 1A0#001122334455667788")      # None (classic quá 8 byte)
parse_line("(1.0) can0 1A0##0" + "00" * 65)          # None (FD quá 64 byte)
```

Những điểm thay đổi và lưu ý:

- **Kiểm tra ID**: tách thành hàm `_parse_id`. Trước đây module chấp nhận mọi độ dài và tự suy ra `is_extended` từ giá trị. Giờ độ dài quyết định loại ID: 3 ký tự là standard (tối đa `0x7FF`), 8 ký tự là extended (tối đa `0x1FFFFFFF`), còn lại trả về `None`. Vì vậy `is_extended` luôn khớp với độ dài ID. Ví dụ `00000123` là extended dù giá trị nhỏ.
- **Ký tự flag của CAN FD**: sau `##` phải có đúng 1 ký tự hex, rồi mới đến data. Flag không được đưa vào `data`, và hiện `Frame` không có trường để lưu nó. Nếu bạn cần BRS/ESI thì có thể thêm trường `flags: int = 0` vào `Frame`.
- **Giới hạn data**: classic tối đa 8 byte, FD tối đa 64 byte. Số ký tự hex của data (không tính flag) vẫn phải chẵn.
- **Độ dài FD hợp lệ**: mình chỉ giới hạn tối đa 64 byte như bạn yêu cầu, chưa kiểm tra tập độ dài FD chuẩn (0-8, 12, 16, 20, 24, 32, 48, 64). Ví dụ data 9 byte vẫn được chấp nhận. Nếu cần chặt hơn, bạn thêm một bước kiểm tra `len(data) in {...}` cho nhánh FD.
- **`stats`**: không đổi. Frame standard `0x123` và extended `0x00000123` có cùng giá trị số nên vẫn gộp chung một khóa. Nếu muốn tách, đổi khóa thành `(can_id, is_extended)`.


=== USER ===
Thêm `filter_by_id(frames, ids, mask=None) -> list[Frame]`: không có mask thì giữ frame có can_id nằm trong ids; có mask thì giữ frame nếu `(can_id & mask) == (id & mask)` với một id bất kỳ trong ids. Giữ thứ tự, không sửa list đầu vào, ids có thể là list hoặc set.

Current file `can_log.py`:
```python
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

```