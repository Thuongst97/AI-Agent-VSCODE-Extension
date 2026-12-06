from collections import deque


class SignalMonitor:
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
        samples = [s for s in self._ts_buf if s is not None]
        if len(samples) < 2:
            return None
        dt = samples[-1][0] - samples[0][0]
        if dt == 0:
            return None
        return (samples[-1][1] - samples[0][1]) / dt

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
