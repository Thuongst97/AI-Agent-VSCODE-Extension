Đã thêm `hysteresis` vào `set_threshold` và cơ chế "chốt" (latch) cho từng phía HIGH/LOW trong `add()`:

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
        self._hysteresis: float = 0.0
        self._high_active = False  # đã báo 'HIGH' và chưa được re-arm
        self._low_active = False   # đã báo 'LOW' và chưa được re-arm

    def set_threshold(self, low: float, high: float, hysteresis: float = 0.0) -> None:
        """Đặt ngưỡng thấp/cao và độ trễ (hysteresis) dùng cho `add()`.

        Gọi lại hàm này sẽ reset trạng thái đã báo của HIGH/LOW.
        """
        if hysteresis < 0:
            raise ValueError("hysteresis must be >= 0")
        self._low = low
        self._high = high
        self._hysteresis = hysteresis
        self._high_active = False
        self._low_active = False

    def add(self, value: float) -> Optional[str]:
        """Thêm một giá trị; giá trị cũ nhất tự bị loại khi vượt quá window.

        Trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, ngược lại None.
        Sau khi đã báo 'HIGH' thì không báo lại cho đến khi có value < high - hysteresis;
        sau khi đã báo 'LOW' thì không báo lại cho đến khi có value > low + hysteresis.
        Chưa set threshold thì luôn trả về None.
        """
        self._buf.append(value)
        if self._low is None or self._high is None:
            return None

        # Re-arm: cho phép báo lại khi giá trị đã quay về đủ xa ngưỡng.
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False

        if value > self._high:
            if not self._high_active:
                self._high_active = True
                return "HIGH"
            return None
        if value < self._low:
            if not self._low_active:
                self._low_active = True
                return "LOW"
            return None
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
m = SignalMonitor(5)
m.set_threshold(10, 50, hysteresis=5)

print(m.add(60))   # 'HIGH'  (lần đầu vượt high)
print(m.add(70))   # None    (đã báo HIGH, chưa re-arm)
print(m.add(48))   # None    (48 chưa < 45 nên vẫn chưa re-arm)
print(m.add(44))   # None    (44 < 45 -> re-arm, nhưng không vượt ngưỡng)
print(m.add(55))   # 'HIGH'  (báo lại được)

print(m.add(5))    # 'LOW'
print(m.add(3))    # None    (đã báo LOW)
print(m.add(14))   # None    (14 chưa > 15)
print(m.add(16))   # None    (16 > 15 -> re-arm)
print(m.add(2))    # 'LOW'
```

Ghi chú:
- Với `hysteresis=0.0` (mặc định), việc re-arm xảy ra khi value < high (hoặc > low), nên một giá trị nằm giữa hai ngưỡng là đủ để báo lại. Khác với trước đây, các lần vượt ngưỡng liên tiếp chỉ báo một lần.
- Điều kiện re-arm là nghiêm ngặt (`<` và `>`), nên value đúng bằng `high - hysteresis` hoặc `low + hysteresis` chưa re-arm.
- Giá trị vẫn luôn được lưu vào window, kể cả khi bị chặn báo.
- Mình thêm `raise ValueError` khi `hysteresis < 0` vì giá trị âm làm vùng re-arm nằm ngoài ngưỡng, không có nghĩa. Nếu bạn không muốn ràng buộc này thì bỏ hai dòng đó đi.
- Gọi lại `set_threshold` sẽ reset trạng thái đã báo. Nếu bạn muốn giữ trạng thái khi chỉ đổi ngưỡng, mình sửa lại.
