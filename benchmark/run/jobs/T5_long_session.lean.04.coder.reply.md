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
