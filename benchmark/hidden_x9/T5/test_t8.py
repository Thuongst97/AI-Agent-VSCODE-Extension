from signal_monitor import SignalMonitor

def test_to_dict():
    m = SignalMonitor(4)
    assert m.to_dict() == {"window": 4, "count": 0, "mean": None, "min": None, "max": None, "last_alert": None}
    m.set_threshold(10, 90)
    m.add(95)
    m.add(50)
    m.add(5)
    m.add(50)
    assert m.to_dict() == {"window": 4, "count": 4, "mean": 50.0, "min": 5, "max": 95, "last_alert": "LOW"}
    m.reset()
    assert m.to_dict()["last_alert"] is None
