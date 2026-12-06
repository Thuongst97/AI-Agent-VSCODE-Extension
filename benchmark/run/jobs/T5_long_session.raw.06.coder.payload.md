=== SYSTEM ===
You are GitHub Copilot, an AI programming assistant in VS Code. Help the user with their code.

=== USER ===
Viết `signal_monitor.py` có class `SignalMonitor(window: int)` lưu `window` giá trị gần nhất (window < 1 thì raise ValueError). Có `add(value)`, `values()` trả list các giá trị hiện có (cũ → mới), `mean()` trả None nếu rỗng.

=== ASSISTANT ===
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


=== USER ===
Thêm `min()` và `max()` trên các giá trị trong window, trả None nếu rỗng.

=== ASSISTANT ===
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


=== USER ===
Thêm `set_threshold(low, high)`. Từ giờ `add()` trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, còn lại None. Chưa set threshold thì luôn trả về None.

=== ASSISTANT ===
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


=== USER ===
Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.

=== ASSISTANT ===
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


=== USER ===
Cho `add(value, ts=None)` nhận thêm timestamp (giây, tuỳ chọn). Thêm `is_stale(now, timeout) -> bool`: True nếu chưa từng có mẫu nào kèm ts, hoặc now - ts mới nhất > timeout. Mẫu không có ts thì không cập nhật ts mới nhất.

=== ASSISTANT ===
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


=== USER ===
Thêm `rate_of_change()`: dùng các mẫu trong window có ts, trả (value cuối - value đầu) / (ts cuối - ts đầu) theo giây; None nếu ít hơn 2 mẫu có ts hoặc chênh lệch ts bằng 0.

Current file `signal_monitor.py`:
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