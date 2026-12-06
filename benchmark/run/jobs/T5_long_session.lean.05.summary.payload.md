=== SYSTEM ===
You compress an earlier part of a coding conversation so another AI can continue it.
Write at most 12 bullet lines in English covering:
- the goal / task
- decisions made and constraints agreed
- files, classes, functions touched (names EXACTLY as written)
- current status: what works, what is still failing
Do not include code. Do not invent anything not in the text. Output only the bullets.

=== USER ===
USER: Viết `signal_monitor.py` có class `SignalMonitor(window: int)` lưu `window` giá trị gần nhất (window < 1 thì raise ValueError). Có `add(value)`, `values()` trả list các giá trị hiện có (cũ → mới), `mean()` trả None nếu rỗng.
ASSISTANT: `signal_monitor.py`
[code omitted]
