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
- Goal: write `signal_monitor.py` with a class `SignalMonitor(window: int)` that keeps the `window` most recent values.
- Constraint: if `window` is less than 1, the constructor raises ValueError.
- Required methods: `add(value)` stores a value; `values()` returns the current values as a list ordered oldest to newest; `mean()` returns None when no values are stored.
- The user's request is in Vietnamese; the assistant's reply names `signal_monitor.py` as the file it wrote.
- Latest request (Vietnamese): add `min()` and `max()` over the values in the window, returning None when empty.
- The assistant's latest reply names `signal_monitor.py` again, but its code is omitted from the transcript, so it is not shown whether `min()` and `max()` were added.
- Status: the transcript does not show whether the file runs, whether the methods behave as specified, or whether any test was run.

NEW EXCHANGE:
USER: Thêm `set_threshold(low, high)`. Từ giờ `add()` trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, còn lại None. Chưa set threshold thì luôn trả về None.
ASSISTANT: `signal_monitor.py`
[code omitted]

`signal_monitor.py`
[code omitted]

`signal_monitor.py`
[code omitted]
