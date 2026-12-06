`hvac_controller.py`
```python
def zone_summary(outside_temp: float, humidity: float, setpoints: dict, current: dict, eco_mode: bool = False) -> list[tuple]:
    defrost = defrost_required(outside_temp, humidity)
    result = []
    for zone in sorted(setpoints):
        target = compute_target_temp(zone, outside_temp, setpoints[zone], eco_mode)
        cur = current.get(zone, target)
        fan = fan_speed_for(target - cur, defrost=defrost)
        result.append((zone, target, fan))
    return result
```
