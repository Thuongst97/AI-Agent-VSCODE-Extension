`can_log.py`
```python
_LINE_RE = re.compile(
    r"^\((\d+(?:\.\d+)?)\)\s+(\S+)\s+([0-9A-Fa-f]+)"
    r"(?:##([0-9A-Fa-f])([0-9A-Fa-f]*)|#([0-9A-Fa-f]*))$"
)
```

`can_log.py`
```python
def parse_line(line: str) -> Frame | None:
    match = _LINE_RE.match(line.strip())
    if match is None:
        return None
    ts_str, channel, id_str, fd_flag, fd_data, classic_data = match.groups()
    is_fd = fd_flag is not None
    data_str = fd_data if is_fd else classic_data
    if len(id_str) == 3:
        is_extended = False
        max_id = 0x7FF
    elif len(id_str) == 8:
        is_extended = True
        max_id = 0x1FFFFFFF
    else:
        return None
    can_id = int(id_str, 16)
    if can_id > max_id:
        return None
    max_bytes = 64 if is_fd else 8
    if len(data_str) % 2 or len(data_str) > max_bytes * 2:
        return None
    return Frame(
        ts=float(ts_str),
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=is_extended,
        is_fd=is_fd,
    )
```
