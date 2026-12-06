Task: In hvac_controller.py, modify `compute_target_temp`: add parameter `eco_mode: bool = False`. When eco_mode is true, add 1.0°C to the target after the outdoor-temperature compensation and the post-zone compensation. Then clamp the result to the range [MIN_TEMP, MAX_TEMP] and round it to 1 decimal place.

Constraints: Other functions remain unchanged.
