`can_log.py`
```python
def filter_by_id(frames: Iterable[Frame], ids: Iterable[int], mask: int | None = None) -> list[Frame]:
    id_list = list(ids)
    if mask is None:
        id_set = set(id_list)
        return [f for f in frames if f.can_id in id_set]
    masked = {i & mask for i in id_list}
    return [f for f in frames if (f.can_id & mask) in masked]
```
