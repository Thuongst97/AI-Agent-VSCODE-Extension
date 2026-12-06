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
[code python 45 dòng đã gửi trước đó: Frame, parse_line, parse_file — xem bản hiện tại trong "Current code"]


=== USER ===
Thêm hàm `stats(frames) -> dict` trả về dict theo can_id, mỗi giá trị là `{'count', 'avg_period_ms', 'min_dlc', 'max_dlc'}`. avg_period_ms là trung bình khoảng cách giữa các frame liên tiếp cùng ID (sắp theo timestamp), đơn vị ms, làm tròn 3 chữ số, None nếu chỉ có 1 frame. dlc là số byte data. Danh sách rỗng trả về {}.

=== ASSISTANT ===
File: can_log.py
[code python 21 dòng đã gửi trước đó: stats — xem bản hiện tại trong "Current code"]


=== USER ===
Hỗ trợ thêm CAN FD và extended ID. CAN FD có dạng `1A0##1DEADBEEF`: sau `##` là 1 ký tự hex flag rồi mới đến data, data tối đa 64 byte, đặt is_fd=True; thiếu ký tự flag thì không hợp lệ. ID 3 ký tự hex là standard (tối đa 0x7FF), ID 8 ký tự hex là extended (tối đa 0x1FFFFFFF, is_extended=True); ID độ dài khác hoặc vượt giới hạn thì trả về None.

=== ASSISTANT ===
File: can_log.py
```python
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
```


=== USER ===
Thêm `filter_by_id(frames, ids, mask=None) -> list[Frame]`: không có mask thì giữ frame có can_id nằm trong ids; có mask thì giữ frame nếu `(can_id & mask) == (id & mask)` với một id bất kỳ trong ids. Giữ thứ tự, không sửa list đầu vào, ids có thể là list hoặc set.

Relevant code:
File: can_log.py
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

```