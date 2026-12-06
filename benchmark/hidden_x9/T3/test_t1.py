from hvac_controller import compute_target_temp

def test_existing_behavior():
    assert compute_target_temp("driver", 22, 22) == 22.0
    assert compute_target_temp("rear_left", 35, 22) == 21.2

def test_eco():
    assert compute_target_temp("driver", 32, 22, True) == 22.0
    assert compute_target_temp("driver", 22, 22, eco_mode=True) == 23.0

def test_clamp():
    assert compute_target_temp("driver", -40, 29) == 30.0
    assert compute_target_temp("driver", 100, 16) == 16.0
    assert compute_target_temp("driver", -40, 29, eco_mode=True) == 30.0
