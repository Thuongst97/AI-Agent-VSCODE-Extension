from can_log import parse_line, stats

def test_stats():
    lines = ["(1.030) can0 100#01", "(1.000) can0 100#01", "(1.010) can0 100#0102", "(1.000) can0 200#"]
    s = stats([parse_line(l) for l in lines])
    assert s[0x100] == {"count": 3, "avg_period_ms": 15.0, "min_dlc": 1, "max_dlc": 2}
    assert s[0x200] == {"count": 1, "avg_period_ms": None, "min_dlc": 0, "max_dlc": 0}

def test_stats_empty():
    assert stats([]) == {}
