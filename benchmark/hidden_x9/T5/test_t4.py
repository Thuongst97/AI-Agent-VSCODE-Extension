from signal_monitor import SignalMonitor

def test_hysteresis_high():
    m = SignalMonitor(5)
    m.set_threshold(10, 90, hysteresis=10)
    assert m.add(100) == "HIGH"
    assert m.add(95) is None
    assert m.add(100) is None
    assert m.add(85) is None
    assert m.add(100) is None
    assert m.add(75) is None
    assert m.add(100) == "HIGH"

def test_hysteresis_low_and_zero():
    m = SignalMonitor(5)
    m.set_threshold(10, 90, hysteresis=5)
    assert m.add(0) == "LOW"
    assert m.add(1) is None
    assert m.add(16) is None
    assert m.add(2) == "LOW"
    m2 = SignalMonitor(5)
    m2.set_threshold(10, 90)
    assert m2.add(95) == "HIGH"
    assert m2.add(96) is None
    assert m2.add(50) is None
    assert m2.add(96) == "HIGH"
