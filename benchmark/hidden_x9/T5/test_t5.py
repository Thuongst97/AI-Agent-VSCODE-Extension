from signal_monitor import SignalMonitor

def test_stale():
    m = SignalMonitor(3)
    assert m.is_stale(now=100, timeout=5) is True
    m.add(1)
    assert m.is_stale(now=100, timeout=5) is True
    m.add(2, ts=97)
    assert m.is_stale(now=100, timeout=5) is False
    assert m.is_stale(now=103, timeout=5) is True
    m.add(3)
    assert m.is_stale(now=101, timeout=5) is False
