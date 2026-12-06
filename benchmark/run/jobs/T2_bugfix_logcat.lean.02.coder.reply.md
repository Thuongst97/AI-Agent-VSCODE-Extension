`vehicle_state.py`
```python
GEAR_MAP = {1: "P", 2: "R", 3: "N", 4: "D", 5: "L"}
```

`vehicle_state.py`
```python
    def average_speed(self) -> float:
        """Average of all received speed samples, in km/h."""
        if not self._speed_samples:
            return 0.0
        return round(sum(self._speed_samples) / len(self._speed_samples), 1)
```
