=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Task: Modify `compute_target_temp` in `hvac_controller.py`.
Constraints: Add parameter `eco_mode: bool = False`. When eco_mode is True, add 1.0°C to the target after the outdoor-temperature compensation and the later zone compensation. Then clamp the result to [MIN_TEMP, MAX_TEMP] and round to 1 decimal place. Leave all other functions unchanged.
Expected behavior: With eco_mode=False the output is the same as before. With eco_mode=True the output includes the +1.0 adjustment, clamped and rounded.

Relevant code:
File: hvac_controller.py (relevant part)
```python
def compute_target_temp(zone: str, outside_temp: float, user_setpoint: float) -> float:
    """Target cabin temperature for a zone.

    Compensates for outside temperature: hot outside -> aim slightly lower,
    cold outside -> aim slightly higher. Rear zones get +0.5C.
    """
    comp = (22.0 - outside_temp) * 0.1
    target = user_setpoint + comp
    if zone.startswith("rear"):
        target += 0.5
    return round(target, 1)
```