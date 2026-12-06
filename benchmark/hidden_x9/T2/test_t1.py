from vehicle_state import VehicleStateTracker

def test_none_speed_ignored():
    t = VehicleStateTracker()
    assert t.handle({"prop": "SPEED", "value": 10}) is True
    assert t.handle({"prop": "SPEED", "value": None}) is False
    assert t.state.speed_kmh == 36.0

def test_none_any_prop():
    t = VehicleStateTracker()
    snap = t.snapshot()
    for p in ["GEAR", "FUEL", "DOOR_LOCK", "HVAC_TEMP", "IGNITION", "ODOMETER"]:
        assert t.handle({"prop": p, "value": None}) is False
    assert t.snapshot() == snap

def test_missing_value_key():
    t = VehicleStateTracker()
    assert t.handle({"prop": "SPEED"}) is False

def test_not_counted():
    t = VehicleStateTracker()
    t.handle({"prop": "SPEED", "value": None})
    assert t.event_count() == 0 and t.history == []

def test_normal():
    t = VehicleStateTracker()
    t.handle({"prop": "SPEED", "value": 20})
    t.handle({"prop": "FUEL", "value": 150})
    assert t.state.speed_kmh == 72.0 and t.state.fuel_pct == 100.0
