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
- Required methods: `add(value)` stores a value, `values()` returns the current values as a list ordered oldest to newest, and `mean()` returns None when no values are stored.
- The user's request is in Vietnamese; the assistant's reply names `signal_monitor.py` as the file it wrote.
- The assistant's reply has its code omitted from the transcript, so the file's contents are not shown here.
- Status: the transcript does not show whether the file runs, whether the methods behave as specified, or whether any test was run.

=== USER ===
Thêm `min()` và `max()` trên các giá trị trong window, trả None nếu rỗng.

=== ASSISTANT ===
`signal_monitor.py`
```python
    def min(self):
        if not self._buf:
            return None
        return min(self._buf)

    def max(self):
        if not self._buf:
            return None
        return max(self._buf)
```


=== USER ===
Thêm `set_threshold(low, high)`. Từ giờ `add()` trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, còn lại None. Chưa set threshold thì luôn trả về None.

=== ASSISTANT ===
`signal_monitor.py`
```python
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)
        self._low = None
        self._high = None
```

`signal_monitor.py`
```python
    def set_threshold(self, low, high):
        self._low = low
        self._high = high
```

`signal_monitor.py`
```python
    def add(self, value):
        self._buf.append(value)
        if self._high is None:
            return None
        if value > self._high:
            return "HIGH"
        if value < self._low:
            return "LOW"
        return None
```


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
Task: Extend `SignalMonitor`.
Constraints: `add(value, ts=None)` takes an optional timestamp in seconds. Add `is_stale(now, timeout) -> bool`. Samples without ts do not update the latest timestamp.
Expected behavior: `is_stale` returns True if no sample with a ts has ever been added, or if now - (latest ts) > timeout.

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
        self._high_latched = False
        self._low_latched = False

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

```