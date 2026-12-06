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
