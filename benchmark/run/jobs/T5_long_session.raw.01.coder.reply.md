Đây là `signal_monitor.py`:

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
```

Ví dụ:

```python
m = SignalMonitor(3)
print(m.mean())      # None
for v in (1, 2, 3, 4):
    m.add(v)
print(m.values())    # [2, 3, 4]
print(m.mean())      # 3.0
```

Ghi chú:
- Dùng `deque(maxlen=window)` nên `add` là O(1) và tự bỏ giá trị cũ nhất.
- `values()` trả về bản sao (list mới), nên sửa list đó không ảnh hưởng dữ liệu bên trong.
