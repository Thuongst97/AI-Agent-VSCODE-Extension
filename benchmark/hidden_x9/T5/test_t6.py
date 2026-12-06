from signal_monitor import SignalMonitor

def test_rate():
    m = SignalMonitor(3)
    assert m.rate_of_change() is None
    m.add(0, ts=0)
    assert m.rate_of_change() is None
    for v, t in [(10, 1), (20, 2), (40, 3)]:
        m.add(v, ts=t)
    assert m.rate_of_change() == 15.0

def test_rate_dt_zero():
    m = SignalMonitor(3)
    m.add(1, ts=5)
    m.add(2, ts=5)
    assert m.rate_of_change() is None
