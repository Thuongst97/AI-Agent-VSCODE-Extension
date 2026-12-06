=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

Summary of earlier conversation:
- Goal: write `signal_monitor.py` containing class `SignalMonitor(window: int)`, which keeps the last `window` values.
- Constraint: if `window` is less than 1, the class raises ValueError.
- Method `add(value)` stores a new value in the monitor.
- Method `values()` returns a list of the stored values ordered oldest to newest.
- Method `mean()` returns None when no values are stored.
- Added request: add methods `min()` and `max()` over the values in the window, each returning None when the window is empty.
- The user's requests are written in Vietnamese; the deliverable is Python code.
- Only file named in the exchange: `signal_monitor.py`.
- The assistant's latest reply names `signal_monitor.py`, but its code is omitted from the transcript, so whether `min()` and `max()` were added is not shown.
- Status: the earlier version of `signal_monitor.py` was produced according to the reply.
- No tests or run results appear in the text, so whether the code works is unverified.

=== USER ===
Thêm `set_threshold(low, high)`. Từ giờ `add()` trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, còn lại None. Chưa set threshold thì luôn trả về None.

=== ASSISTANT ===
`signal_monitor.py`
[python block, 18 lines, sent earlier: __init__, set_threshold, add — see "Current code" for the latest version]


=== USER ===
Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.

=== ASSISTANT ===
`signal_monitor.py`
[python block, 30 lines, sent earlier: __init__, add, set_threshold — see "Current code" for the latest version]


=== USER ===
Cho `add(value, ts=None)` nhận thêm timestamp (giây, tuỳ chọn). Thêm `is_stale(now, timeout) -> bool`: True nếu chưa từng có mẫu nào kèm ts, hoặc now - ts mới nhất > timeout. Mẫu không có ts thì không cập nhật ts mới nhất.

=== ASSISTANT ===
`signal_monitor.py`
```python
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_active = False
        self._low_active = False
        self._last_ts = None

    def add(self, value, ts=None):
        self._buf.append(value)
        if ts is not None:
            self._last_ts = ts
        if self._low is None or self._high is None:
            return None
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False
        if value > self._high and not self._high_active:
            self._high_active = True
            return 'HIGH'
        if value < self._low and not self._low_active:
            self._low_active = True
            return 'LOW'
        return None

    def is_stale(self, now, timeout) -> bool:
        if self._last_ts is None:
            return True
        return now - self._last_ts > timeout
```


=== USER ===
Thêm `rate_of_change()`: dùng các mẫu trong window có ts, trả (value cuối - value đầu) / (ts cuối - ts đầu) theo giây; None nếu ít hơn 2 mẫu có ts hoặc chênh lệch ts bằng 0.

Relevant code:
File: signal_monitor.py
```python
from collections import deque


class SignalMonitor:
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_active = False
        self._low_active = False
        self._last_ts = None

    def add(self, value, ts=None):
        self._buf.append(value)
        if ts is not None:
            self._last_ts = ts
        if self._low is None or self._high is None:
            return None
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False
        if value > self._high and not self._high_active:
            self._high_active = True
            return 'HIGH'
        if value < self._low and not self._low_active:
            self._low_active = True
            return 'LOW'
        return None

    def values(self):
        return list(self._buf)

    def mean(self):
        if not self._buf:
            return None
        return sum(self._buf) / len(self._buf)

    def min(self):
        if not self._buf:
            return None
        return min(self._buf)

    def max(self):
        if not self._buf:
            return None
        return max(self._buf)

    def set_threshold(self, low, high, hysteresis=0.0):
        self._low = low
        self._high = high
        self._hysteresis = hysteresis
        self._high_active = False
        self._low_active = False

    def is_stale(self, now, timeout) -> bool:
        if self._last_ts is None:
            return True
        return now - self._last_ts > timeout

```