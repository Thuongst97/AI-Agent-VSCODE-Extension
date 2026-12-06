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
- Earlier request (Vietnamese): add `min()` and `max()` over the window's values, returning None when empty; the transcript does not show whether these were added.
- New request (Vietnamese): add `set_threshold(low, high)`.
- Agreed behaviour: from now on `add()` returns 'HIGH' if value > high, 'LOW' if value < low, otherwise None.
- Agreed behaviour: until a threshold is set, `add()` always returns None.
- The assistant's latest reply names `signal_monitor.py` three times, but its code is omitted, so it is not shown what was changed.
- Status: the transcript does not show whether `set_threshold` was implemented, whether the file runs, or whether any test was run.

NEW EXCHANGE:
USER: Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis.
ASSISTANT: `signal_monitor.py`
[code omitted]

`signal_monitor.py`
[code omitted]

`signal_monitor.py`
[code omitted]
