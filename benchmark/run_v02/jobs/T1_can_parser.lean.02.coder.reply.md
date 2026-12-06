File: can_log.py
```python
def stats(frames) -> dict:
    grouped = {}
    for frame in frames:
        grouped.setdefault(frame.can_id, []).append(frame)
    result = {}
    for can_id, items in grouped.items():
        timestamps = sorted(f.ts for f in items)
        dlcs = [len(f.data) for f in items]
        if len(timestamps) > 1:
            avg_period_ms = round(
                (timestamps[-1] - timestamps[0]) / (len(timestamps) - 1) * 1000, 3
            )
        else:
            avg_period_ms = None
        result[can_id] = {
            "count": len(items),
            "avg_period_ms": avg_period_ms,
            "min_dlc": min(dlcs),
            "max_dlc": max(dlcs),
        }
    return result
```
