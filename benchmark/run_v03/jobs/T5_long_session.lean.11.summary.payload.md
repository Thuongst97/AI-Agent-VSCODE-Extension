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
- Task: a `SignalMonitor(window: int)` class in `signal_monitor.py` that keeps the last `window` values.
- Constraint: a `window` below 1 raises ValueError.
- Existing methods: `add(value)` stores a value, `values()` lists stored values oldest to newest, and `mean()` gives None when empty.
- Requested addition: `min()` and `max()` over the window, each None when the window is empty.
- Whether `min()` and `max()` were actually added is not shown in the transcript.
- Newly requested: `set_threshold(low, high)` sets the thresholds used by `add()`.
- Under the new rule, `add()` returns 'HIGH' for value > high, 'LOW' for value < low, and None otherwise.
- Until a threshold is set, `add()` always returns None.
- Users write requests in Vietnamese; the deliverable is Python code.
- The latest assistant reply names `signal_monitor.py` with its code omitted, so whether `set_threshold` was implemented is unverified.
- No tests or run results appear in the text, so whether any code works is unverified.

NEW EXCHANGE:
USER: Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.
ASSISTANT: `signal_monitor.py`
[code omitted]
