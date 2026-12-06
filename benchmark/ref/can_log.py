import re
from dataclasses import dataclass
@dataclass
class Frame:
    ts: float; channel: str; can_id: int; data: bytes; is_extended: bool = False; is_fd: bool = False
RE = re.compile(r'^\((\d+(?:\.\d+)?)\)\s+(\S+)\s+([0-9A-Fa-f]+)(##|#)(.*)$')
def parse_line(line):
    m = RE.match(line.strip())
    if not m: return None
    ts, ch, ids, sep, rest = m.groups()
    if len(ids) == 3: ext = False; cid = int(ids, 16); 
    elif len(ids) == 8: ext = True; cid = int(ids, 16)
    else: return None
    if (not ext and cid > 0x7FF) or (ext and cid > 0x1FFFFFFF): return None
    fd = sep == '##'
    if fd:
        if len(rest) < 1 or not re.fullmatch(r'[0-9A-Fa-f]', rest[0]): return None
        rest = rest[1:]
    if len(rest) % 2 or (rest and not re.fullmatch(r'[0-9A-Fa-f]+', rest)): return None
    data = bytes.fromhex(rest)
    if len(data) > (64 if fd else 8): return None
    return Frame(float(ts), ch, cid, data, ext, fd)
def parse_file(lines): return [f for f in map(parse_line, lines) if f]
def stats(frames):
    out = {}
    by = {}
    for f in frames: by.setdefault(f.can_id, []).append(f)
    for cid, fs in by.items():
        fs = sorted(fs, key=lambda f: f.ts); ts = [f.ts for f in fs]
        d = [b - a for a, b in zip(ts, ts[1:])]
        out[cid] = {"count": len(fs), "avg_period_ms": round(sum(d)/len(d)*1000, 3) if d else None,
                    "min_dlc": min(len(f.data) for f in fs), "max_dlc": max(len(f.data) for f in fs)}
    return out
def filter_by_id(frames, ids, mask=None):
    ids = list(ids)
    if mask is None: return [f for f in frames if f.can_id in ids]
    return [f for f in frames if any((f.can_id & mask) == (i & mask) for i in ids)]
