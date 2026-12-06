from hvac_controller import fan_speed_for

def test_steps():
    for d, lv in [(0, 1), (0.99, 1), (1, 2), (-2.5, 2), (3, 3), (5.99, 3), (6, 4), (-10, 4)]:
        assert fan_speed_for(d) == lv, d

def test_defrost():
    assert fan_speed_for(0.5, defrost=True) == 4
    assert fan_speed_for(0.5, True) == 4
