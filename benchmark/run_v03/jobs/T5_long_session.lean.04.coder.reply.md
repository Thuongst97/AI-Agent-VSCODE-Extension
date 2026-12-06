`signal_monitor.py`
```python
    def __init__(self, window: int):
        if window < 1:
            raise ValueError("window must be >= 1")
        self._buf = deque(maxlen=window)
        self._low = None
        self._high = None
        self._hysteresis = 0.0
        self._high_active = False
        self._low_active = False

    def add(self, value):
        self._buf.append(value)
        if self._low is None or self._high is None:
            return None
        if self._high_active and value < self._high - self._hysteresis:
            self._high_active = False
        if self._low_active and value > self._low + self._hysteresis:
            self._low_active = False
        if value > self._high and not self._high_active:
            self._high_active = True
            return 'HIGH'
        if value < self._low and not self._low_active:
            self._low_active = True
            return 'LOW'
        return None

    def set_threshold(self, low, high, hysteresis=0.0):
        self._low = low
        self._high = high
        self._hysteresis = hysteresis
        self._high_active = False
        self._low_active = False
```
