File: can_log.py
```python
def parse_line(line) -> Frame | None:
    match = _LINE_RE.fullmatch(line.strip())
    if match is None:
        return None
    ts_str, channel, id_str, data_str = match.groups()
    try:
        ts = float(ts_str)
    except ValueError:
        return None
    if not math.isfinite(ts):
        return None
    if _HEX_RE.fullmatch(id_str) is None:
        return None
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
    is_fd = data_str.startswith("#")
    if is_fd:
        flag_and_data = data_str[1:]
        if _HEX_RE.fullmatch(flag_and_data) is None:
            return None
        data_str = flag_and_data[1:]
        max_len = 128
    else:
        max_len = 16
    if _HEX_OR_EMPTY_RE.fullmatch(data_str) is None:
        return None
    if len(data_str) % 2 != 0 or len(data_str) > max_len:
        return None
    return Frame(
        ts=ts,
        channel=channel,
        can_id=can_id,
        data=bytes.fromhex(data_str),
        is_extended=is_extended,
        is_fd=is_fd,
    )
```
