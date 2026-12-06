Đã thêm `set_threshold(low, high)` và `add()` giờ trả về `'HIGH'`, `'LOW'` hoặc `None`:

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
        self._low: Optional[float] = None
        self._high: Optional[float] = None

    def set_threshold(self, low: float, high: float) -> None:
        """Đặt ngưỡng thấp/cao dùng cho `add()`."""
        self._low = low
        self._high = high

    def add(self, value: float) -> Optional[str]:
        """Thêm một giá trị; giá trị cũ nhất tự bị loại khi vượt quá window.

        Trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, ngược lại None.
        Chưa set threshold thì luôn trả về None.
        """
        self._buf.append(value)
        if self._low is None or self._high is None:
            return None
        if value > self._high:
            return "HIGH"
        if value < self._low:
            return "LOW"
        return None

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
print(m.add(100))        # None (chưa set threshold)
m.set_threshold(10, 50)
print(m.add(100))        # 'HIGH'
print(m.add(5))          # 'LOW'
print(m.add(30))         # None
print(m.values())        # [100, 5, 30]
```

Ghi chú:
- Giá trị luôn được lưu vào window, kể cả khi vượt ngưỡng.
- So sánh là nghiêm ngặt (`>` và `<`), nên value đúng bằng `low` hoặc `high` trả về `None`.
- `set_threshold` không kiểm tra `low <= high`. Nếu bạn muốn, mình thêm `raise ValueError` khi `low > high`.
