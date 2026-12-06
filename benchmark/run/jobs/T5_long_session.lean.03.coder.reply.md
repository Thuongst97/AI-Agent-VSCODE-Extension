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
