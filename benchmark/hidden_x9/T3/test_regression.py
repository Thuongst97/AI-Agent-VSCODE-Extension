import hvac_controller as h

def test_untouched_functions(golden):
    assert h.humidity_comp_v0(25, 50) == golden["humidity_comp_v0"]
    assert h.humidity_comp_v27(30, 85) == golden["humidity_comp_v27"]
    assert h.smooth_sensor_v13([20, 30, 90, 40]) == golden["smooth_sensor_v13"]
    assert list(h.air_blend_v41(120, True)) == golden["air_blend_v41"]
    assert h.humidity_comp_v45(10, 5) == golden["humidity_comp_v45"]
    assert h.smooth_sensor_v46([55.5, 60, 70]) == golden["smooth_sensor_v46"]
    assert h.defrost_required(2, 95) == golden["defrost"]
