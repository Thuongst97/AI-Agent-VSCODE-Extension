`signal_monitor.py`
```python
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._window = window
        self._buf = deque(maxlen=window)
        self._ts = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None
        self._last_alert = None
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
            self._last_alert = "HIGH"
            return "HIGH"
        if value < self._low and not self._low_latched:
            self._low_latched = True
            self._last_alert = "LOW"
            return "LOW"
        return None
```

`signal_monitor.py`
```python
    def reset(self):
        self._buf.clear()
        self._ts.clear()
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None
        self._last_alert = None
```

`signal_monitor.py`
```python
    def to_dict(self):
        return {
            "window": self._window,
            "count": len(self._buf),
            "mean": self.mean(),
            "min": self.min(),
            "max": self.max(),
            "last_alert": self._last_alert,
        }
```
