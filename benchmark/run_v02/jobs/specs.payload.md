=== SYSTEM ===
Rewrite the developer request below into a concise English task spec for a coding AI.
Rules:
- Keep every placeholder like ⟦CODE_1⟧ exactly as is and in place. Never remove or modify them.
- Keep identifiers, file names, error messages, numbers EXACTLY as written.
- Translate and compress ONLY what the request states. Never add requirements, defaults, compatibility promises, examples or "expected behavior" that the request does not say explicitly. When unsure, keep the original wording.
- Use this shape (omit empty sections):
Task: ...
Constraints: ...
- No extra commentary. Output only the spec.

Apply the rules above to EACH request below independently. Return ONE JSON object mapping each key to its spec string.

=== USER ===
{
 "T1_can_parser#0": "Viết module Python `can_log.py` để parse log candump. Mỗi dòng có dạng `(1701234567.123456) can0 1A0#DEADBEEF` (timestamp trong ngoặc, tên kênh, CAN ID hex, dấu #, data hex). Cần dataclass `Frame(ts: float, channel: str, can_id: int, data: bytes, is_extended: bool = False, is_fd: bool = False)`, hàm `parse_line(line) -> Frame | None` (bỏ khoảng trắng đầu cuối, chấp nhận hex chữ thường, data có thể rỗng `1A0#`; dòng sai định dạng, timestamp không phải số, ID không phải hex, data số ký tự lẻ hoặc data quá 8 byte thì trả về None), và `parse_file(lines) -> list[Frame]` bỏ qua dòng lỗi, giữ thứ tự.",
 "T4_someip#0": "Viết module `someip.py`: dataclass `SomeIpHeader(service_id, method_id, length, client_id, session_id, protocol_version=1, interface_version=1, message_type=0, return_code=0)`. Hàm `serialize_header(h) -> bytes` ra đúng 16 byte big-endian theo thứ tự: service_id (2B), method_id (2B), length (4B), client_id (2B), session_id (2B), protocol_version, interface_version, message_type, return_code (mỗi cái 1B); giá trị vượt phạm vi thì raise ValueError. Hàm `deserialize_header(data) -> SomeIpHeader` đọc 16 byte đầu (bỏ qua byte thừa), thiếu byte thì raise ValueError."
}