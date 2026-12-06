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
Task: Modify `fan_speed_for` in `hvac_controller.py`.
Constraints: Use this table on |delta|: < 1 returns 1, < 3 returns 2, < 6 returns 3, otherwise returns 4. Add parameter `defrost: bool = False`.
Expected behavior: When defrost is True, the function always returns 4.

Relevant code:
File: hvac_controller.py (relevant part)
```python
def fan_speed_for(delta: float) -> int:
    """Fan level from temperature delta (target - current)."""
    level = int(abs(delta) * 2)
    return level
```