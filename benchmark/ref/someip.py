import struct
from dataclasses import dataclass
@dataclass
class SomeIpHeader:
    service_id: int; method_id: int; length: int; client_id: int; session_id: int
    protocol_version: int = 1; interface_version: int = 1; message_type: int = 0; return_code: int = 0
F = ">HHIHHBBBB"
def serialize_header(h):
    try: return struct.pack(F, h.service_id, h.method_id, h.length, h.client_id, h.session_id, h.protocol_version, h.interface_version, h.message_type, h.return_code)
    except struct.error as e: raise ValueError(e)
def deserialize_header(b):
    if len(b) < 16: raise ValueError("short")
    return SomeIpHeader(*struct.unpack(F, b[:16]))
def build_message(service_id, method_id, client_id, session_id, payload, message_type=0, interface_version=1):
    return serialize_header(SomeIpHeader(service_id, method_id, 8 + len(payload), client_id, session_id, 1, interface_version, message_type, 0)) + payload
def parse_message(data):
    h = deserialize_header(data)
    if h.length != len(data) - 8 or h.protocol_version != 1: raise ValueError("bad")
    return h, data[16:]
def encode_tlv(items):
    out = b""
    for t, v in items:
        if not (0 <= t <= 0xFFFF) or len(v) > 0xFFFF: raise ValueError
        out += struct.pack(">HH", t, len(v)) + v
    return out
def decode_tlv(data):
    i, out = 0, []
    while i < len(data):
        if i + 4 > len(data): raise ValueError
        t, l = struct.unpack(">HH", data[i:i+4]); i += 4
        if i + l > len(data): raise ValueError
        out.append((t, data[i:i+l])); i += l
    return out
