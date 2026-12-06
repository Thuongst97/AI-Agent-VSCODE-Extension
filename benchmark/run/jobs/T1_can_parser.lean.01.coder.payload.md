=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Task: Write Python module `can_log.py` that parses candump log lines.
Constraints: Line format is `(1701234567.123456) can0 1A0#DEADBEEF` (timestamp in parentheses, channel name, CAN ID in hex, `#`, data in hex). Define dataclass `Frame(ts: float, channel: str, can_id: int, data: bytes, is_extended: bool = False, is_fd: bool = False)`. `parse_line(line) -> Frame | None` strips leading and trailing whitespace and accepts lowercase hex. Empty data (`1A0#`) is allowed. `parse_file(lines) -> list[Frame]` skips bad lines and keeps order.
Expected behavior: `parse_line` returns None for a malformed line, a non-numeric timestamp, a non-hex ID, odd-length data, or data longer than 8 bytes.