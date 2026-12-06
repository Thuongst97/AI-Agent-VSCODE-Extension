`signal_monitor.py`
```python
    def reset(self):
        self._buf.clear()
        self._ts_buf.clear()
        self._high_active = False
        self._low_active = False
        self._last_ts = None
```
