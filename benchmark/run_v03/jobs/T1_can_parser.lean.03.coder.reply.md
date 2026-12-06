File: can_log.py
```python
_LINE_RE = re.compile(
    r"^\(([^()]*)\)\s+(\S+)\s+([0-9A-Fa-f]+)(##?)([0-9A-Fa-f]*)$"
)


def parse_line(line: str) -> Frame | None:
    match = _LINE_RE.match(line.strip())
    if match is None:
        return None
    ts_str, channel, id_str, sep, data_str = match.groups()
    try:
        ts = float(ts_str)
    except ValueError:
        return None
    if not math.isfinite(ts):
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
    is_fd = sep == "##"
    if is_fd:
        if not data_str:
            return None
        data_str = data_str[1:]
        max_len = 128
    else:
        max_len = 16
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
