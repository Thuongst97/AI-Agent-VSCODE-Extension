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
        self._last_alert = None

    def add(self, value, ts=None):
        self._buf.append(value)
        self._ts.append(ts)
        if ts is not None:
            self._last_ts = ts
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False
        alert = None
        if self._high is not None and value > self._high and not self._high_active:
            self._high_active = True
            alert = 'HIGH'
        elif self._low is not None and value < self._low and not self._low_active:
            self._low_active = True
            alert = 'LOW'
        if alert is not None:
            self._last_alert = alert
        return alert

    def reset(self):
        self._buf.clear()
        self._ts.clear()
        self._high_active = False
        self._low_active = False
        self._last_ts = None
        self._last_alert = None

    def to_dict(self):
        return {
            'window': self._buf.maxlen,
            'count': len(self._buf),
            'mean': self.mean(),
            'min': self.min(),
            'max': self.max(),
            'last_alert': self._last_alert,
        }
```
