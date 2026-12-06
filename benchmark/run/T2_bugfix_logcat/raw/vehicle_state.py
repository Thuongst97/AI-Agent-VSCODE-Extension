"""Vehicle state tracker used by the dashboard service.

Receives property events from the vehicle HAL bridge as dicts:
    {"prop": "SPEED", "value": 12.5}        # m/s
    {"prop": "GEAR", "value": 4}
and keeps an up-to-date VehicleState.
"""
import json
import time
from dataclasses import dataclass, asdict, field
from typing import Optional

GEAR_MAP = {1: "P", 2: "R", 3: "N", 4: "D", 5: "L"}
IGNITION_MAP = {0: "OFF", 1: "ACC", 2: "ON", 3: "START"}

FUEL_MIN = 0.0
FUEL_MAX = 100.0
HVAC_MIN = 16.0
HVAC_MAX = 30.0
HISTORY_LIMIT = 200


@dataclass
class VehicleState:
    speed_kmh: float = 0.0
    gear: str = "P"
    fuel_pct: float = 100.0
    doors_locked: bool = True
    hvac_temp: float = 22.0
    ignition: str = "OFF"
    odometer_km: float = 0.0


@dataclass
class EventRecord:
    prop: str
    value: object
    ts: float = field(default_factory=time.time)


class VehicleStateTracker:
    def __init__(self):
        self.state = VehicleState()
        self.history = []
        self._speed_samples = []
        self._event_count = 0
        self._handlers = {
            "SPEED": self._apply_speed,
            "GEAR": self._apply_gear,
            "FUEL": self._apply_fuel,
            "DOOR_LOCK": self._apply_door_lock,
            "HVAC_TEMP": self._apply_hvac,
            "IGNITION": self._apply_ignition,
            "ODOMETER": self._apply_odometer,
        }

    # ------------------------------------------------------------------ events
    def handle(self, event: dict) -> bool:
        """Apply one event. Returns True if the event was applied.

        Events whose "value" is missing or None are ignored: nothing is
        applied, recorded or counted, and False is returned.
        """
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

    def handle_many(self, events) -> int:
        applied = 0
        for e in events:
            if self.handle(e):
                applied += 1
        return applied

    def _record(self, prop, value):
        self.history.append(EventRecord(prop, value))
        if len(self.history) > HISTORY_LIMIT:
            self.history.pop(0)

    # ---------------------------------------------------------------- handlers
    def _apply_speed(self, value):
        self.state.speed_kmh = round(value * 3.6, 1)
        self._speed_samples.append(self.state.speed_kmh)

    def _apply_gear(self, value):
        self.state.gear = GEAR_MAP.get(value, "?")

    def _apply_fuel(self, value):
        self.state.fuel_pct = max(FUEL_MIN, min(FUEL_MAX, float(value)))

    def _apply_door_lock(self, value):
        self.state.doors_locked = bool(value)

    def _apply_hvac(self, value):
        self.state.hvac_temp = max(HVAC_MIN, min(HVAC_MAX, float(value)))

    def _apply_ignition(self, value):
        self.state.ignition = IGNITION_MAP.get(value, "UNKNOWN")

    def _apply_odometer(self, value):
        v = float(value)
        if v >= self.state.odometer_km:
            self.state.odometer_km = v

    # ----------------------------------------------------------------- queries
    def average_speed(self) -> float:
        """Average of all received speed samples, in km/h."""
        if not self._speed_samples:
            return 0.0
        return round(sum(self._speed_samples) / len(self._speed_samples), 1)

    def max_speed(self) -> float:
        return max(self._speed_samples) if self._speed_samples else 0.0

    def is_moving(self) -> bool:
        return self.state.speed_kmh > 0.5

    def needs_refuel(self, threshold: float = 10.0) -> bool:
        return self.state.fuel_pct < threshold

    def is_parked(self) -> bool:
        return self.state.gear == "P" and not self.is_moving()

    def can_unlock_doors(self) -> bool:
        return self.is_parked() or self.state.ignition == "OFF"

    def describe(self) -> str:
        s = self.state
        return (
            f"{s.speed_kmh:.1f} km/h, gear {s.gear}, fuel {s.fuel_pct:.0f}%, "
            f"doors {'locked' if s.doors_locked else 'unlocked'}, "
            f"hvac {s.hvac_temp:.1f}C, ignition {s.ignition}"
        )

    def last_n_events(self, n: int):
        if n <= 0:
            return []
        return self.history[-n:]

    def events_for(self, prop: str):
        return [r for r in self.history if r.prop == prop]

    def event_count(self) -> int:
        return self._event_count

    # ------------------------------------------------------------ persistence
    def snapshot(self) -> dict:
        return asdict(self.state)

    def to_json(self) -> str:
        return json.dumps(self.snapshot(), sort_keys=True)

    @classmethod
    def from_json(cls, text: str) -> "VehicleStateTracker":
        t = cls()
        data = json.loads(text)
        for k, v in data.items():
            if hasattr(t.state, k):
                setattr(t.state, k, v)
        return t

    def reset(self):
        self.state = VehicleState()
        self.history.clear()
        self._speed_samples.clear()
        self._event_count = 0


def replay(events, tracker: Optional[VehicleStateTracker] = None) -> VehicleStateTracker:
    """Replay a list of recorded events into a (new) tracker."""
    t = tracker or VehicleStateTracker()
    t.handle_many(events)
    return t


def load_events(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
