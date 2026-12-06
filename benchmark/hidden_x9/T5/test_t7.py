from signal_monitor import SignalMonitor

def test_reset():
    m = SignalMonitor(3)
    m.set_threshold(10, 90)
    assert m.add(95, ts=1) == "HIGH"
    m.reset()
    assert m.values() == [] and m.mean() is None
    assert m.is_stale(now=1, timeout=100) is True
    assert m.add(96) == "HIGH"
