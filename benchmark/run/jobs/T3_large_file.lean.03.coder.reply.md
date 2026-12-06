`hvac_controller.py`
```python
def fan_speed_for(delta: float, defrost: bool = False) -> int:
    """Fan level from temperature delta (target - current)."""
    if defrost:
        return 4
    d = abs(delta)
    if d < 1:
        return 1
    if d < 3:
        return 2
    if d < 6:
        return 3
    return 4
```
