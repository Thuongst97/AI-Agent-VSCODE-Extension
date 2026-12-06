from signal_monitor import SignalMonitor

def test_no_threshold():
    m = SignalMonitor(5)
    assert m.add(1000) is None

def test_alerts():
    m = SignalMonitor(5)
    m.set_threshold(10, 90)
    assert m.add(50) is None
    assert m.add(95) == "HIGH"
    assert m.add(50) is None
    assert m.add(5) == "LOW"
    assert m.add(10) is None
    assert m.add(91) == "HIGH"
