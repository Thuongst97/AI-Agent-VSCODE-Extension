`signal_monitor.py`
```python
    def reset(self):
        self._buf.clear()
        self._ts.clear()
        self._high_latched = False
        self._low_latched = False
        self._latest_ts = None
```
