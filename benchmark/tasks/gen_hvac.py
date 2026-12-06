"""Generate a large (~600 line) hvac_controller.py starter file (deterministic)."""
import random

random.seed(7)
HEAD = '''"""HVAC controller logic for multi-zone climate control (legacy module)."""
import math
from typing import Dict, List, Optional, Tuple

MIN_TEMP = 16.0
MAX_TEMP = 30.0
DEFAULT_SETPOINT = 22.0
ZONES = ["driver", "passenger", "rear_left", "rear_right"]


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


def fan_speed_for(delta: float) -> int:
    """Fan level from temperature delta (target - current)."""
    level = int(abs(delta) * 2)
    return level

'''

TEMPLATES = [
    '''def {name}(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant {i}."""
    base = temp * {a} + humidity * {b}
    if humidity > {h}:
        base -= {c}
    elif humidity < {l}:
        base += {c} / 2
    result = max(0.0, min(100.0, base))
    for _ in range({loops}):
        result = result * 0.99 + {d}
    return round(result, 3)
''',
    '''def {name}(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant {i}."""
    if not values:
        return None
    weights = [{a} ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > {h}:
        smoothed = {h} + (smoothed - {h}) * {b}
    return round(smoothed, 3)
''',
    '''def {name}(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant {i}."""
    fresh = 100
    if ac_on:
        fresh -= {loops} * 5
    if speed_kmh > {h}:
        fresh -= int((speed_kmh - {h}) * {b})
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc
''',
]


def build() -> str:
    parts = [HEAD]
    names = []
    for i in range(48):
        t = TEMPLATES[i % 3]
        name = ["humidity_comp", "smooth_sensor", "air_blend"][i % 3] + f"_v{i}"
        names.append(name)
        parts.append(t.format(
            name=name, i=i,
            a=round(random.uniform(0.3, 0.9), 2), b=round(random.uniform(0.1, 0.5), 2),
            c=round(random.uniform(1, 5), 2), d=round(random.uniform(0.01, 0.2), 3),
            h=random.randint(40, 80), l=random.randint(10, 30), loops=random.randint(2, 6),
        ))
        parts.append("\n")
    parts.append('''def defrost_required(outside_temp: float, humidity: float) -> bool:
    """Windshield defrost heuristic."""
    dew = outside_temp - (100 - humidity) / 5
    return outside_temp < 5 and dew > outside_temp - 3


def zone_names() -> List[str]:
    return list(ZONES)
''')
    return "".join(parts), names


if __name__ == "__main__":
    src, names = build()
    open("hvac_controller.py", "w").write(src)
    print(len(src.splitlines()), "lines")
