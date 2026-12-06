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
