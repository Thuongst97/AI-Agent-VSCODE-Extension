`signal_monitor.py`
```python
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._window = window
        self._buf = deque(maxlen=window)
        self._ts_buf = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_active = False
        self._low_active = False
        self._last_ts = None
        self._last_alert = None

    def add(self, value, ts=None):
        self._buf.append(value)
        self._ts_buf.append((ts, value) if ts is not None else None)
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
            self._last_alert = 'HIGH'
            return 'HIGH'
        if value < self._low and not self._low_active:
            self._low_active = True
            self._last_alert = 'LOW'
            return 'LOW'
        return None

    def reset(self):
        self._buf.clear()
        self._ts_buf.clear()
        self._high_active = False
        self._low_active = False
        self._last_ts = None
        self._last_alert = None

    def to_dict(self):
        return {
            'window': self._window,
            'count': len(self._buf),
            'mean': self.mean(),
            'min': self.min(),
            'max': self.max(),
            'last_alert': self._last_alert,
        }
```
