`can_log.py`
```python
from collections import defaultdict
```

`can_log.py`
```python
def stats(frames: Iterable[Frame]) -> dict:
    groups: dict[int, list[Frame]] = defaultdict(list)
    for frame in frames:
        groups[frame.can_id].append(frame)
    result = {}
    for can_id, group in groups.items():
        group.sort(key=lambda f: f.ts)
        count = len(group)
        avg_period_ms = None
        if count > 1:
            avg_period_ms = round((group[-1].ts - group[0].ts) / (count - 1) * 1000, 3)
        dlcs = [len(f.data) for f in group]
        result[can_id] = {
            "count": count,
            "avg_period_ms": avg_period_ms,
            "min_dlc": min(dlcs),
            "max_dlc": max(dlcs),
        }
    return result
```
