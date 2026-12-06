File: can_log.py
```python
def stats(frames: Iterable[Frame]) -> dict:
    groups: dict[int, list[Frame]] = {}
    for frame in frames:
        groups.setdefault(frame.can_id, []).append(frame)
    result: dict[int, dict] = {}
    for can_id, group in groups.items():
        group.sort(key=lambda f: f.ts)
        dlcs = [len(f.data) for f in group]
        if len(group) > 1:
            avg_period_ms = round(
                (group[-1].ts - group[0].ts) * 1000 / (len(group) - 1), 3
            )
        else:
            avg_period_ms = None
        result[can_id] = {
            "count": len(group),
            "avg_period_ms": avg_period_ms,
            "min_dlc": min(dlcs),
            "max_dlc": max(dlcs),
        }
    return result
```
