=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

Summary of earlier conversation:
- Task: a `SignalMonitor(window: int)` class in `signal_monitor.py` that keeps the last `window` values.
- Constraint: a `window` below 1 raises ValueError.
- Existing methods: `add(value)` stores a value, `values()` lists stored values oldest to newest, and `mean()` gives None when empty.
- Requested addition: `min()` and `max()` over the window, each None when the window is empty.
- Whether `min()` and `max()` were actually added is not shown in the transcript.
- Newly requested: `set_threshold(low, high)` sets the thresholds used by `add()`.
- Under the new rule, `add()` returns 'HIGH' for value > high, 'LOW' for value < low, and None otherwise.
- Until a threshold is set, `add()` always returns None.
- Users write requests in Vietnamese; the deliverable is Python code.
- The latest assistant reply names `signal_monitor.py` with its code omitted, so whether `set_threshold` was implemented is unverified.
- No tests or run results appear in the text, so whether any code works is unverified.

=== USER ===
Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.

=== ASSISTANT ===
`signal_monitor.py`
[code python 28 dòng đã gửi trước đó: __init__, set_threshold, add — xem bản hiện tại trong "Current code"]


=== USER ===
Cho `add(value, ts=None)` nhận thêm timestamp (giây, tuỳ chọn). Thêm `is_stale(now, timeout) -> bool`: True nếu chưa từng có mẫu nào kèm ts, hoặc now - ts mới nhất > timeout. Mẫu không có ts thì không cập nhật ts mới nhất.

=== ASSISTANT ===
`signal_monitor.py`
[code python 29 dòng đã gửi trước đó: __init__, add, is_stale — xem bản hiện tại trong "Current code"]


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
        self._high_active = False
        self._low_active = False
        self._last_ts = None

    def add(self, value, ts=None):
        self._buf.append(value)
        self._ts.append(ts)
        if ts is not None:
            self._last_ts = ts
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False
        if self._high is not None and value > self._high and not self._high_active:
            self._high_active = True
            return 'HIGH'
        if self._low is not None and value < self._low and not self._low_active:
            self._low_active = True
            return 'LOW'
        return None

    def rate_of_change(self):
        samples = [(v, t) for v, t in zip(self._buf, self._ts) if t is not None]
        if len(samples) < 2:
            return None
        dt = samples[-1][1] - samples[0][1]
        if dt == 0:
            return None
        return (samples[-1][0] - samples[0][0]) / dt
```

Cần thêm deque `_ts` song song với `_buf` để biết mẫu nào trong window có ts.


=== USER ===
Thêm `reset()`: xoá hết giá trị, trạng thái cảnh báo và ts, nhưng giữ window và threshold.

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
        self._high_active = False
        self._low_active = False
        self._last_ts = None

    def add(self, value, ts=None):
        self._buf.append(value)
        self._ts.append(ts)
        if ts is not None:
            self._last_ts = ts
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False
        if self._high is not None and value > self._high and not self._high_active:
            self._high_active = True
            return 'HIGH'
        if self._low is not None and value < self._low and not self._low_active:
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

    def rate_of_change(self):
        samples = [(v, t) for v, t in zip(self._buf, self._ts) if t is not None]
        if len(samples) < 2:
            return None
        dt = samples[-1][1] - samples[0][1]
        if dt == 0:
            return None
        return (samples[-1][0] - samples[0][0]) / dt

```