=== SYSTEM ===
You compress an earlier part of a coding conversation so another AI can continue it.
Write at most 12 bullet lines in English covering:
- the goal / task
- decisions made and constraints agreed
- files, classes, functions touched (names EXACTLY as written)
- current status: what works, what is still failing
Do not include code. Do not invent anything not in the text. Output only the bullets.

=== USER ===
EXISTING SUMMARY:
- Goal: write `signal_monitor.py` containing class `SignalMonitor(window: int)`, which keeps the last `window` values.
- Constraint: if `window` is less than 1, the class raises ValueError.
- Method `add(value)` stores a new value in the monitor.
- Method `values()` returns a list of the stored values ordered oldest to newest.
- Method `mean()` returns None when no values are stored.
- The user's request was written in Vietnamese; the deliverable is Python code.
- Only file named in the exchange: `signal_monitor.py`.
- The assistant's reply names `signal_monitor.py`, but its code is omitted from the transcript.
- No class or function names beyond `SignalMonitor`, `add`, `values` and `mean` appear in the text.
- Status: the file was produced according to the reply.
- No tests or run results appear in the text, so whether the code works is unverified.

NEW EXCHANGE:
USER: Thêm `min()` và `max()` trên các giá trị trong window, trả None nếu rỗng.
ASSISTANT: `signal_monitor.py`
[code omitted]
