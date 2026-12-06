=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Trong hvac_controller.py, sửa `compute_target_temp`: thêm tham số `eco_mode: bool = False`; khi eco_mode thì cộng thêm 1.0°C vào target (sau phần bù nhiệt ngoài trời và bù zone sau), sau đó kẹp kết quả trong khoảng [MIN_TEMP, MAX_TEMP] rồi làm tròn 1 chữ số. Các hàm khác giữ nguyên.

=== ASSISTANT ===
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


=== USER ===
Tests are failing:
```
...F                                                                     [100%]
=================================== FAILURES ===================================
__________________________________ test_clamp __________________________________
test_t1.py:12: in test_clamp
    assert compute_target_temp("driver", -40, 29) == 30.0
E   AssertionError: assert 35.2 == 30.0
E    +  where 35.2 = compute_target_temp('driver', -40, 29)
=========================== short test summary info ============================
FAILED test_t1.py::test_clamp - AssertionError: assert 35.2 == 30.0
1 failed, 3 passed in 0.02s
```
Please fix.

=== ASSISTANT ===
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

Việc kẹp [MIN_TEMP, MAX_TEMP] phải áp dụng cho mọi trường hợp, không chỉ khi `eco_mode=True`.


=== USER ===
Sửa `fan_speed_for` theo bảng bậc: |delta| < 1 → 1, < 3 → 2, < 6 → 3, còn lại → 4. Thêm tham số `defrost: bool = False`, khi defrost thì luôn trả về 4.

=== ASSISTANT ===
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


=== USER ===
Task: Add `zone_summary(outside_temp, humidity, setpoints: dict, current: dict, eco_mode=False) -> list[tuple]` to `hvac_controller.py`.
Constraints: Return a list of `(zone, target, fan)` tuples sorted by zone name. Include only zones that are in setpoints. target = compute_target_temp(zone, outside_temp, setpoint, eco_mode). fan = fan_speed_for(target - current temperature of the zone, defrost=defrost_required(outside_temp, humidity)). If a zone is not in current, use target as its current temperature.
Expected behavior: Each zone in setpoints yields one tuple, and the list is sorted by zone name.

Relevant code:
File: hvac_controller.py (relevant part)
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

def defrost_required(outside_temp: float, humidity: float) -> bool:
    """Windshield defrost heuristic."""
    dew = outside_temp - (100 - humidity) / 5
    return outside_temp < 5 and dew > outside_temp - 3
```