Đã thêm tham số `ts` cho `add()` và method `is_stale(now, timeout)`:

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
        self._last_ts: Optional[float] = None  # ts của mẫu gần nhất có kèm ts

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

    def add(self, value: float, ts: Optional[float] = None) -> Optional[str]:
        """Thêm một giá trị (kèm timestamp tuỳ chọn, đơn vị giây).

        Giá trị cũ nhất tự bị loại khi vượt quá window.
        Nếu `ts` không phải None thì cập nhật ts mới nhất; mẫu không có ts
        thì không thay đổi ts mới nhất.

        Trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, ngược lại None.
        Sau khi đã báo 'HIGH' thì không báo lại cho đến khi có value < high - hysteresis;
        sau khi đã báo 'LOW' thì không báo lại cho đến khi có value > low + hysteresis.
        Chưa set threshold thì luôn trả về None.
        """
        self._buf.append(value)
        if ts is not None:
            self._last_ts = ts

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

    def is_stale(self, now: float, timeout: float) -> bool:
        """True nếu chưa từng có mẫu nào kèm ts, hoặc now - ts mới nhất > timeout."""
        if self._last_ts is None:
            return True
        return now - self._last_ts > timeout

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
print(m.is_stale(100, 5))     # True  (chưa có mẫu nào kèm ts)

m.add(1.0)                    # không có ts
print(m.is_stale(100, 5))     # True  (mẫu không ts không được tính)

m.add(2.0, ts=98)
print(m.is_stale(100, 5))     # False (100 - 98 = 2 <= 5)
print(m.is_stale(103, 5))     # False (103 - 98 = 5, không > 5)
print(m.is_stale(104, 5))     # True  (104 - 98 = 6 > 5)

m.add(3.0)                    # không ts -> ts mới nhất vẫn là 98
print(m.is_stale(104, 5))     # True
```

Ghi chú:
- Dùng `ts is not None` chứ không dùng `if ts:`, nên `ts=0` vẫn được coi là timestamp hợp lệ.
- So sánh là nghiêm ngặt (`>`), nên `now - ts == timeout` chưa bị coi là stale.
- "ts mới nhất" ở đây là ts của lần gọi `add` gần nhất có kèm ts, không phải giá trị ts lớn nhất. Nếu ts đến không theo thứ tự (ví dụ ts nhỏ hơn lần trước) thì nó vẫn ghi đè. Nếu bạn muốn lấy `max(ts)`, mình đổi thành `self._last_ts = ts if self._last_ts is None else max(self._last_ts, ts)`.
- `ts` được lưu riêng, không gắn với giá trị trong window, nên khi mẫu có ts bị đẩy ra khỏi window thì `is_stale` không bị ảnh hưởng.
- `set_threshold` không reset ts.
