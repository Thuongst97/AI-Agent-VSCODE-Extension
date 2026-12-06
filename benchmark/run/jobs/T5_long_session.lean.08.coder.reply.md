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
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None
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
            return "HIGH"
        if value < self._low and not self._low_latched:
            self._low_latched = True
            return "LOW"
        return None
```

`signal_monitor.py`
```python
    def rate_of_change(self):
        pairs = [(v, t) for v, t in zip(self._buf, self._ts) if t is not None]
        if len(pairs) < 2:
            return None
        dt = pairs[-1][1] - pairs[0][1]
        if dt == 0:
            return None
        return (pairs[-1][0] - pairs[0][0]) / dt
```

Mình thêm deque `_ts` song song với `_buf` để mẫu và ts luôn khớp nhau khi cửa sổ trượt. "Đầu" và "cuối" được lấy theo thứ tự thêm vào, không theo giá trị ts.
