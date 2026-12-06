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
[python block, 14 lines, sent earlier: SignalMonitor, __init__, add, values, mean — see "Current code" for the latest version]


=== USER ===
Thêm `min()` và `max()` trên các giá trị trong window, trả None nếu rỗng.

=== ASSISTANT ===
`signal_monitor.py`
[python block, 8 lines, sent earlier: min, max — see "Current code" for the latest version]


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

    def set_threshold(self, low, high):
        self._low = low
        self._high = high

    def add(self, value):
        self._buf.append(value)
        if self._low is None or self._high is None:
            return None
        if value > self._high:
            return 'HIGH'
        if value < self._low:
            return 'LOW'
        return None
```


=== USER ===
Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.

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
        if self._low is None or self._high is None:
            return None
        if value > self._high:
            return 'HIGH'
        if value < self._low:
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

    def set_threshold(self, low, high):
        self._low = low
        self._high = high

```