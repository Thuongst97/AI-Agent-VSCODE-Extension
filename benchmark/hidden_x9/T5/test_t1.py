import pytest
from signal_monitor import SignalMonitor

def test_window():
    m = SignalMonitor(window=3)
    assert m.mean() is None and m.values() == []
    for v in [1, 2, 3, 4]:
        m.add(v)
    assert m.values() == [2, 3, 4] and m.mean() == 3.0

def test_bad_window():
    with pytest.raises(ValueError):
        SignalMonitor(0)
