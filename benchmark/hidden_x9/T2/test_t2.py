from vehicle_state import VehicleStateTracker

def test_gear():
    t = VehicleStateTracker()
    for v, g in [(4, "D"), (5, "L"), (1, "P"), (2, "R"), (3, "N")]:
        t.handle({"prop": "GEAR", "value": v})
        assert t.state.gear == g

def test_average_speed():
    t = VehicleStateTracker()
    for e in [("SPEED", 10), ("GEAR", 4), ("SPEED", 20), ("FUEL", 50), ("SPEED", 30)]:
        t.handle({"prop": e[0], "value": e[1]})
    assert t.average_speed() == 72.0

def test_average_with_none():
    t = VehicleStateTracker()
    t.handle({"prop": "SPEED", "value": 10})
    t.handle({"prop": "SPEED", "value": None})
    t.handle({"prop": "GEAR", "value": 1})
    assert t.average_speed() == 36.0
