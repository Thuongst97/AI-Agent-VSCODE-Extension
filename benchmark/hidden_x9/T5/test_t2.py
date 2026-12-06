from signal_monitor import SignalMonitor

def test_min_max():
    m = SignalMonitor(3)
    assert m.min() is None and m.max() is None
    for v in [5, -1, 7, 3]:
        m.add(v)
    assert m.min() == -1 and m.max() == 7
    m.add(4)
    assert m.min() == 3 and m.max() == 7
