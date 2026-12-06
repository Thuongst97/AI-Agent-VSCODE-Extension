File: can_log.py
```python
def filter_by_id(frames, ids, mask=None) -> list[Frame]:
    if mask is None:
        wanted = frozenset(ids)
        return [f for f in frames if f.can_id in wanted]
    masked = frozenset(i & mask for i in ids)
    return [f for f in frames if (f.can_id & mask) in masked]
```
