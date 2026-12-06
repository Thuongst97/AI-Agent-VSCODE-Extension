=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

Summary of earlier conversation:
- Goal: write `signal_monitor.py` with a class `SignalMonitor(window: int)` that keeps the `window` most recent values.
- Constraint: if `window` is less than 1, the constructor raises ValueError.
- Required methods: `add(value)` stores a value; `values()` returns the current values as a list ordered oldest to newest; `mean()` returns None when no values are stored.
- Earlier request (Vietnamese): add `min()` and `max()` over the window's values, returning None when empty; the transcript does not show whether these were added.
- New request (Vietnamese): add `set_threshold(low, high)`.
- Agreed behaviour: from now on `add()` returns 'HIGH' if value > high, 'LOW' if value < low, otherwise None.
- Agreed behaviour: until a threshold is set, `add()` always returns None.
- The assistant's latest reply names `signal_monitor.py` three times, but its code is omitted, so it is not shown what was changed.
- Status: the transcript does not show whether `set_threshold` was implemented, whether the file runs, or whether any test was run.

=== USER ===
Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.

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
        self._high_latched = False
        self._low_latched = False
```

`signal_monitor.py`
```python
    def add(self, value):
        self._buf.append(value)
        if self._high is None:
            return None
        if self._high_latched and value < self._high - self._hysteresis:
            self._high_latched = False
        if self._low_latched and value > self._low + self._hysteresis:
            self._low_latched = False
        if value > self._high and not self._high_latched:
            self._high_latched = True
            return "HIGH"
        if value < self._low and not self._low_latched:
            self._low_latched = True
            return "LOW"
        return None
```

`signal_monitor.py`
```python
    def set_threshold(self, low, high, hysteresis=0.0):
        self._low = low
        self._high = high
        self._hysteresis = hysteresis
        self._high_latched = False
        self._low_latched = False
```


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
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None
```

`signal_monitor.py`
```python
    def add(self, value, ts=None):
        self._buf.append(value)
        if ts is not None and (self._latest_ts is None or ts > self._latest_ts):
            self._latest_ts = ts
        if self._high is None:
            return None
        if self._high_latched and value < self._high - self._hysteresis:
            self._high_latched = False
        if self._low_latched and value > self._low + self._hysteresis:
            self._low_latched = False
        if value > self._high and not self._high_latched:
            self._high_latched = True
            return "HIGH"
        if value < self._low and not self._low_latched:
            self._low_latched = True
            return "LOW"
        return None
```

`signal_monitor.py`
```python
    def is_stale(self, now, timeout) -> bool:
        if self._latest_ts is None:
            return True
        return now - self._latest_ts > timeout
```

Mình lấy ts lớn nhất đã thấy làm "latest", nên mẫu đến trễ với ts cũ hơn sẽ không làm lùi mốc này.


=== USER ===
Thêm `rate_of_change()`: dùng các mẫu trong window có ts, trả (value cuối - value đầu) / (ts cuối - ts đầu) theo giây; None nếu ít hơn 2 mẫu có ts hoặc chênh lệch ts bằng 0.

=== ASSISTANT ===
`signal_monitor.py`
```python
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)
        self._ts = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None
```

`signal_monitor.py`
```python
    def add(self, value, ts=None):
        self._buf.append(value)
        self._ts.append(ts)
        if ts is not None and (self._latest_ts is None or ts > self._latest_ts):
            self._latest_ts = ts
        if self._high is None:
            return None
        if self._high_latched and value < self._high - self._hysteresis:
            self._high_latched = False
        if self._low_latched and value > self._low + self._hysteresis:
            self._low_latched = False
        if value > self._high and not self._high_latched:
            self._high_latched = True
            return "HIGH"
        if value < self._low and not self._low_latched:
            self._low_latched = True
            return "LOW"
        return None
```

`signal_monitor.py`
```python
    def rate_of_change(self):
        pairs = [(v, t) for v, t in zip(self._buf, self._ts) if t is not None]
        if len(pairs) < 2:
            return None
        dt = pairs[-1][1] - pairs[0][1]
        if dt == 0:
            return None
        return (pairs[-1][0] - pairs[0][0]) / dt
```

Mình thêm deque `_ts` song song với `_buf` để mẫu và ts luôn khớp nhau khi cửa sổ trượt. "Đầu" và "cuối" được lấy theo thứ tự thêm vào, không theo giá trị ts.


=== USER ===
Task: Add `reset()` to `SignalMonitor`.
Constraints: Clear all values, the alert state, and the timestamps. Keep the window and the threshold settings.
Expected behavior: After reset, the object behaves as it did before any data was added, with the same window and thresholds.

Relevant code:
File: signal_monitor.py
```python
from collections import deque


class SignalMonitor:
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)
        self._ts = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None

    def add(self, value, ts=None):
        self._buf.append(value)
        self._ts.append(ts)
        if ts is not None and (self._latest_ts is None or ts > self._latest_ts):
            self._latest_ts = ts
        if self._high is None:
            return None
        if self._high_latched and value < self._high - self._hysteresis:
            self._high_latched = False
        if self._low_latched and value > self._low + self._hysteresis:
            self._low_latched = False
        if value > self._high and not self._high_latched:
            self._high_latched = True
            return "HIGH"
        if value < self._low and not self._low_latched:
            self._low_latched = True
            return "LOW"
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
        self._high_latched = False
        self._low_latched = False

    def is_stale(self, now, timeout) -> bool:
        if self._latest_ts is None:
            return True
        return now - self._latest_ts > timeout

    def rate_of_change(self):
        pairs = [(v, t) for v, t in zip(self._buf, self._ts) if t is not None]
        if len(pairs) < 2:
            return None
        dt = pairs[-1][1] - pairs[0][1]
        if dt == 0:
            return None
        return (pairs[-1][0] - pairs[0][0]) / dt

```