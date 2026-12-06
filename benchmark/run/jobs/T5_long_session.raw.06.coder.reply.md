Đã thêm `rate_of_change()`. Để biết mẫu nào trong window có ts, mình thêm một deque song song `_ts_buf` (cùng `maxlen=window`), mỗi lần `add` đều append ts (có thể là `None`) nên hai deque luôn thẳng hàng:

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
        self._ts_buf: Deque[Optional[float]] = deque(maxlen=window)  # ts song song với _buf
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
        self._ts_buf.append(ts)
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

    def rate_of_change(self) -> Optional[float]:
        """Tốc độ thay đổi (đơn vị/giây) giữa mẫu có ts đầu và cuối trong window.

        Trả về (value cuối - value đầu) / (ts cuối - ts đầu), hoặc None nếu có
        ít hơn 2 mẫu có ts trong window hoặc chênh lệch ts bằng 0.
        """
        timed = [(v, t) for v, t in zip(self._buf, self._ts_buf) if t is not None]
        if len(timed) < 2:
            return None
        (first_v, first_ts), (last_v, last_ts) = timed[0], timed[-1]
        dt = last_ts - first_ts
        if dt == 0:
            return None
        return (last_v - first_v) / dt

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
m = SignalMonitor(4)
print(m.rate_of_change())      # None (chưa có mẫu nào)

m.add(10.0, ts=0)
print(m.rate_of_change())      # None (mới có 1 mẫu có ts)

m.add(99.0)                    # không ts -> bị bỏ qua khi tính
m.add(20.0, ts=5)
print(m.rate_of_change())      # 2.0  ((20 - 10) / (5 - 0))

m.add(50.0, ts=5)
m.add(70.0, ts=5)              # đẩy mẫu (10.0, ts=0) ra khỏi window
print(m.values())              # [99.0, 20.0, 50.0, 70.0]
print(m.rate_of_change())      # None (các mẫu có ts đều ts=5 -> chênh lệch 0)
```

Ghi chú:
- "Đầu" và "cuối" là mẫu có ts cũ nhất và mới nhất theo thứ tự thêm vào trong window, không phải ts nhỏ nhất/lớn nhất. Nếu ts đến không theo thứ tự thì kết quả có thể âm hoặc đổi dấu. Nếu bạn muốn sắp theo ts trước khi tính, mình sửa.
- Chỉ tính các mẫu còn trong window: mẫu có ts bị đẩy ra khỏi window thì không còn góp vào `rate_of_change()`. Điều này khác với `is_stale`, vì `_last_ts` vẫn được lưu riêng.
- Mẫu không có ts vẫn chiếm một chỗ trong window nhưng bị bỏ qua khi tính rate.
- Chỉ dùng hai mẫu đầu/cuối, không phải hồi quy tuyến tính, nên nhạy với nhiễu ở hai mẫu này.
- `ts=0` vẫn hợp lệ vì mình kiểm tra `t is not None`.
- Mỗi lần gọi là O(window).
