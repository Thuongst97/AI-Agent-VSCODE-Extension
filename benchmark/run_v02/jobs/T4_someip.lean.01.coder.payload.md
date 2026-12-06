=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Task: Write module `someip.py`. Provide dataclass `SomeIpHeader(service_id, method_id, length, client_id, session_id, protocol_version=1, interface_version=1, message_type=0, return_code=0)`, function `serialize_header(h) -> bytes`, and function `deserialize_header(data) -> SomeIpHeader`.
Constraints:
- `serialize_header` returns exactly 16 bytes, big-endian, in this order: service_id (2 bytes), method_id (2 bytes), length (4 bytes), client_id (2 bytes), session_id (2 bytes), protocol_version, interface_version, message_type, return_code (1 byte each).
- `serialize_header` raises ValueError for values outside their range.
- `deserialize_header` reads the first 16 bytes and ignores any extra bytes.
- `deserialize_header` raises ValueError if there are fewer than 16 bytes.