=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Viết `signal_monitor.py` có class `SignalMonitor(window: int)` lưu `window` giá trị gần nhất (window < 1 thì raise ValueError). Có `add(value)`, `values()` trả list các giá trị hiện có (cũ → mới), `mean()` trả None nếu rỗng.

=== ASSISTANT ===
`signal_monitor.py`
```python
from collections import deque


class SignalMonitor:
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)

    def add(self, value):
        self._buf.append(value)

    def values(self):
        return list(self._buf)

    def mean(self):
        if not self._buf:
            return None
        return sum(self._buf) / len(self._buf)
```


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
Task: Add hysteresis to `SignalMonitor` by changing the signature to `set_threshold(low, high, hysteresis=0.0)`.
Constraints: After 'HIGH' has been reported, do not report 'HIGH' again until a value < high - hysteresis is seen. At that point, reporting 'HIGH' is allowed again. Same rule for 'LOW': after 'LOW' has been reported, do not report 'LOW' again until a value > low + hysteresis is seen.
Expected behavior: Repeated values inside the band do not produce repeated alerts.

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

    def add(self, value):
        self._buf.append(value)
        if self._high is None:
            return None
        if value > self._high:
            return "HIGH"
        if value < self._low:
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

    def set_threshold(self, low, high):
        self._low = low
        self._high = high

```