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

=== USER ===
Trong hvac_controller.py, sửa `compute_target_temp`: thêm tham số `eco_mode: bool = False`; khi eco_mode thì cộng thêm 1.0°C vào target (sau phần bù nhiệt ngoài trời và bù zone sau), sau đó kẹp kết quả trong khoảng [MIN_TEMP, MAX_TEMP] rồi làm tròn 1 chữ số. Các hàm khác giữ nguyên.