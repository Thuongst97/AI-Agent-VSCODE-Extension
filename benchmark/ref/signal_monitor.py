class SignalMonitor:
    def __init__(self, window):
        if window < 1: raise ValueError
        self.window = window; self._low = self._high = None; self._hyst = 0.0; self.reset()
    def reset(self):
        self._v = []; self._hl = self._ll = False; self._last_ts = None; self._last_alert = None
    def values(self): return [v for v, _ in self._v]
    def add(self, value, ts=None):
        self._v.append((value, ts)); self._v = self._v[-self.window:]
        if ts is not None: self._last_ts = ts
        a = None
        if self._high is not None:
            if self._hl and value < self._high - self._hyst: self._hl = False
            if self._ll and value > self._low + self._hyst: self._ll = False
            if value > self._high and not self._hl: a = "HIGH"; self._hl = True
            elif value < self._low and not self._ll: a = "LOW"; self._ll = True
        if a: self._last_alert = a
        return a
    def mean(self): v = self.values(); return sum(v)/len(v) if v else None
    def min(self): v = self.values(); return min(v) if v else None
    def max(self): v = self.values(); return max(v) if v else None
    def set_threshold(self, low, high, hysteresis=0.0): self._low, self._high, self._hyst = low, high, hysteresis
    def is_stale(self, now, timeout): return self._last_ts is None or now - self._last_ts > timeout
    def rate_of_change(self):
        p = [(v, t) for v, t in self._v if t is not None]
        if len(p) < 2 or p[-1][1] == p[0][1]: return None
        return (p[-1][0] - p[0][0]) / (p[-1][1] - p[0][1])
    def to_dict(self):
        return {"window": self.window, "count": len(self._v), "mean": self.mean(), "min": self.min(), "max": self.max(), "last_alert": self._last_alert}
