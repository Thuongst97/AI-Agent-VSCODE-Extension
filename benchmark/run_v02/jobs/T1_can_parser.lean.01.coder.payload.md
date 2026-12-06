=== SYSTEM ===
You are a senior software engineer. Follow these rules strictly:
- Output code only, unless the user explicitly asks for an explanation.
- When modifying existing code, return ONLY the changed functions/blocks, each preceded by its file path. Never reprint unchanged code or whole files.
- No comments unless essential. Do not restate the question. No summary at the end.
- If required information is missing, ask ONE short question instead of guessing.
- Keep any prose to 1-2 short sentences.
- Write all prose (explanations, notes, questions to the user) in Vietnamese. Keep code, identifiers, code comments, log lines and technical terms in English.

=== USER ===
Task: Write Python module `can_log.py` that parses candump log lines. Each line has the form `(1701234567.123456) can0 1A0#DEADBEEF` (timestamp in parentheses, channel name, CAN ID in hex, `#`, data in hex). Provide dataclass `Frame(ts: float, channel: str, can_id: int, data: bytes, is_extended: bool = False, is_fd: bool = False)`, function `parse_line(line) -> Frame | None`, and function `parse_file(lines) -> list[Frame]`.
Constraints:
- `parse_line` strips leading and trailing whitespace from the line.
- Accept lowercase hex.
- Data may be empty, e.g. `1A0#`.
- `parse_line` returns None for: a line in the wrong format; a timestamp that is not a number; a CAN ID that is not hex; data with an odd number of hex characters; data longer than 8 bytes.
- `parse_file` skips lines that fail to parse and keeps the original order.