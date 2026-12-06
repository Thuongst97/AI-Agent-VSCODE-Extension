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
