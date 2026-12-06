from hvac_controller import zone_summary

def test_basic():
    r = zone_summary(22, 50, {"passenger": 24, "driver": 22}, {"driver": 20, "passenger": 24})
    assert r == [("driver", 22.0, 2), ("passenger", 24.0, 1)]

def test_defrost():
    assert zone_summary(2, 95, {"driver": 22}, {"driver": 22}) == [("driver", 24.0, 4)]

def test_missing_current_and_eco():
    assert zone_summary(22, 50, {"rear_left": 20}, {}) == [("rear_left", 20.5, 1)]
    assert zone_summary(22, 50, {"driver": 22}, {"driver": 22}, eco_mode=True) == [("driver", 23.0, 2)]
