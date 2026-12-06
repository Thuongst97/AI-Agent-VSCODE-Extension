`vehicle_state.py`
```python
    def handle(self, event: dict) -> bool:
        """Apply one event. Returns True if the event was applied."""
        prop = event.get("prop")
        handler = self._handlers.get(prop)
        if handler is None:
            return False
        value = event.get("value")
        if value is None:
            return False
        handler(value)
        self._event_count += 1
        self._record(prop, value)
        return True
```
