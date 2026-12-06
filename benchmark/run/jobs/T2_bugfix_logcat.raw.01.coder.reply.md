**Nguyên nhân:** trong logcat có dòng `event {'prop': 'SPEED', 'value': None}`. `handle()` gọi `handler(event["value"])` mà không kiểm tra, nên `_apply_speed` thực hiện `None * 3.6` và ném `TypeError`. Exception này làm chết event loop và process dashboard (pid 2210).

**Cách sửa** trong `vehicle_state.py`, hàm `handle()`:

```python
    def handle(self, event: dict) -> bool:
        """Apply one event. Returns True if the event was applied.

        Events whose "value" is missing or None are ignored: nothing is
        applied, recorded or counted, and False is returned.
        """
        prop = event.get("prop")
        handler = self._handlers.get(prop)
        if handler is None:
            return False
        value = event.get("value")
        if value is None:
            return False
        handler(value)
        self._event_count += 1
        self._record(prop, value)
        return True
```

Hành vi sau khi sửa:
- Event `{"prop": "SPEED", "value": None}` hoặc dict thiếu key `"value"` thì `handle()` trả về `False`.
- Việc kiểm tra nằm trong `handle()` và chạy trước khi gọi handler, nên áp dụng cho mọi prop (SPEED, GEAR, FUEL, DOOR_LOCK, HVAC_TEMP, IGNITION, ODOMETER).
- Khi bỏ qua, `state`, `_event_count`, `history` và `_speed_samples` đều không đổi.
- `handle_many()` và `replay()` tự đúng theo, vì chỉ đếm những event mà `handle()` trả về `True`.
- Chỉ kiểm tra `is None`, không dùng `if not value`. Các giá trị `0`, `0.0` và `False` vẫn hợp lệ. Ví dụ `GEAR=0`, `SPEED=0` hay `DOOR_LOCK=False` vẫn được áp dụng bình thường.

**Lưu ý, em chưa sửa vì ngoài yêu cầu:**
- `average_speed()` chia cho `self._event_count` (tính cả event không phải SPEED) thay vì `len(self._speed_samples)`. Kết quả trung bình tốc độ sẽ bị sai.
- `GEAR_MAP` có 2 key (`2` và `4`) cùng map sang `"R"`. Có thể đó là typo, ví dụ `4` đáng lẽ là `"D"`.

Anh muốn em sửa luôn hai điểm này không?
