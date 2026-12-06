`hvac_controller.py`
```python
def compute_target_temp(zone: str, outside_temp: float, user_setpoint: float, eco_mode: bool = False) -> float:
    """Target cabin temperature for a zone.

    Compensates for outside temperature: hot outside -> aim slightly lower,
    cold outside -> aim slightly higher. Rear zones get +0.5C.
    """
    comp = (22.0 - outside_temp) * 0.1
    target = user_setpoint + comp
    if zone.startswith("rear"):
        target += 0.5
    if eco_mode:
        target += 1.0
        target = max(MIN_TEMP, min(MAX_TEMP, target))
    return round(target, 1)
```

Việc giới hạn [MIN_TEMP, MAX_TEMP] chỉ áp dụng khi `eco_mode=True` để kết quả khi `eco_mode=False` giữ nguyên như trước.
