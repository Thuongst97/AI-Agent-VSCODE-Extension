Đã thêm `min()` và `max()` vào `SignalMonitor`:

```python
from collections import deque
from typing import Deque, List, Optional


class SignalMonitor:
    """Lưu `window` giá trị gần nhất của một tín hiệu."""

    def __init__(self, window: int) -> None:
        if window < 1:
            raise ValueError("window must be >= 1")
        self._window = window
        self._buf: Deque[float] = deque(maxlen=window)

    def add(self, value: float) -> None:
        """Thêm một giá trị; giá trị cũ nhất tự bị loại khi vượt quá window."""
        self._buf.append(value)

    def values(self) -> List[float]:
        """Trả về list các giá trị hiện có, từ cũ đến mới."""
        return list(self._buf)

    def mean(self) -> Optional[float]:
        """Trung bình các giá trị hiện có, hoặc None nếu rỗng."""
        if not self._buf:
            return None
        return sum(self._buf) / len(self._buf)

    def min(self) -> Optional[float]:
        """Giá trị nhỏ nhất trong window, hoặc None nếu rỗng."""
        if not self._buf:
            return None
        return min(self._buf)

    def max(self) -> Optional[float]:
        """Giá trị lớn nhất trong window, hoặc None nếu rỗng."""
        if not self._buf:
            return None
        return max(self._buf)
```

Ví dụ:

```python
m = SignalMonitor(3)
print(m.min(), m.max())   # None None
for v in (5, 1, 4, 2):
    m.add(v)
print(m.values())         # [1, 4, 2]
print(m.min(), m.max())   # 1 4
```

Ghi chú:
- Trong thân method `min`/`max`, tên `min` và `max` vẫn gọi hàm built-in, vì tên method chỉ nằm trong namespace của class chứ không che built-in trong phạm vi hàm.
- Mỗi lần gọi là O(window), phù hợp với window nhỏ. Nếu window lớn và gọi thường xuyên, có thể dùng monotonic deque để đạt O(1) amortized. Bạn cần thì mình viết.
