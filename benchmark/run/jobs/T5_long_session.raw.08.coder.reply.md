Đã thêm `to_dict()`. Để biết cảnh báo gần nhất, mình thêm thuộc tính `_last_alert`. `add()` cập nhật nó mỗi khi trả về `'HIGH'` hoặc `'LOW'`, và `reset()` đưa nó về `None`.

```python
from collections import deque
from typing import Any, Deque, Dict, List, Optional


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
        self._last_alert: Optional[str] = None  # cảnh báo khác None gần nhất kể từ lần reset cuối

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
        Mỗi khi trả về cảnh báo khác None, cảnh báo đó được ghi nhận làm `last_alert`.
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
                self._last_alert = "HIGH"
                return "HIGH"
            return None
        if value < self._low:
            if not self._low_active:
                self._low_active = True
                self._last_alert = "LOW"
                return "LOW"
            return None
        return None

    def reset(self) -> None:
        """Xoá giá trị, ts, trạng thái và cảnh báo gần nhất; giữ nguyên window và threshold."""
        self._buf.clear()
        self._ts_buf.clear()
        self._last_ts = None
        self._high_active = False
        self._low_active = False
        self._last_alert = None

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

    def to_dict(self) -> Dict[str, Any]:
        """Trả về snapshot trạng thái hiện tại dưới dạng dict.

        Các key: 'window', 'count', 'mean', 'min', 'max', 'last_alert'.
        """
        return {
            "window": self._window,
            "count": len(self._buf),
            "mean": self.mean(),
            "min": self.min(),
            "max": self.max(),
            "last_alert": self._last_alert,
        }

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
print(m.to_dict())
# {'window': 3, 'count': 0, 'mean': None, 'min': None, 'max': None, 'last_alert': None}

m.set_threshold(10, 50)
m.add(60)    # 'HIGH'
m.add(30)    # None
m.add(5)     # 'LOW'
m.add(20)    # None (mẫu 60 bị đẩy ra khỏi window)
print(m.to_dict())
# {'window': 3, 'count': 3, 'mean': 18.333333333333332, 'min': 5, 'max': 30, 'last_alert': 'LOW'}

m.reset()
print(m.to_dict())
# {'window': 3, 'count': 0, 'mean': None, 'min': None, 'max': None, 'last_alert': None}
```

Ghi chú:
- `last_alert` chỉ ghi nhận cảnh báo mà `add()` thực sự trả về. Mẫu vượt ngưỡng nhưng bị chặn bởi hysteresis (`add()` trả `None`) không làm thay đổi nó.
- Cảnh báo cũ vẫn giữ nguyên khi các mẫu sau đó trở lại bình thường, cho đến khi có cảnh báo mới hoặc `reset()`.
- `last_alert` độc lập với window. Mẫu gây ra cảnh báo bị đẩy ra khỏi window thì `last_alert` vẫn còn, như ví dụ trên (`max` là 30 nhưng `last_alert` vẫn là `'LOW'`).
- `set_threshold()` không xoá `last_alert`, vì bạn chỉ yêu cầu xoá khi `reset()`. Nếu bạn muốn xoá luôn khi đổi ngưỡng, mình thêm một dòng.
- `to_dict()` tái sử dụng `mean()`, `min()`, `max()` nên khi window rỗng cả ba đều là `None`.
- Dict trả về là bản mới mỗi lần gọi, chỉ chứa giá trị đơn giản, nên có thể dùng thẳng với `json.dumps`.
