Em sửa hai chỗ trong `vehicle_state.py`.

**Bug 1: gear 4 hiển thị `R`.** `GEAR_MAP` có hai key (`2` và `4`) cùng map sang `"R"`. Đây đúng là typo như em đã nhắc ở lượt trước. Đổi key `4` thành `"D"`, giữ nguyên `2: "R"`:

```python
GEAR_MAP = {1: "P", 2: "R", 3: "N", 4: "D", 5: "L"}
```

**Bug 2: `average_speed()` sai.** Hàm chia tổng tốc độ cho `self._event_count`, tức là tính cả event GEAR, FUEL và các prop khác. Phải chia cho số mẫu tốc độ `len(self._speed_samples)`:

```python
    def average_speed(self) -> float:
        """Average of all received speed samples, in km/h."""
        if not self._speed_samples:
            return 0.0
        return round(sum(self._speed_samples) / len(self._speed_samples), 1)
```

Kiểm tra lại với ca QA báo:
- SPEED 10, 20, 30 m/s thành 36.0, 72.0, 108.0 km/h. Tổng là 216.0.
- Trước khi sửa: 216.0 / 5 (3 SPEED + GEAR + FUEL) = 43.2, khớp với kết quả sai QA thấy.
- Sau khi sửa: 216.0 / 3 = 72.0, đúng như mong đợi.

Các điểm cần lưu ý:
- Không đụng tới `event_count()`. Hàm này vẫn đếm mọi event đã áp dụng, đúng như yêu cầu ở lượt trước.
- Phần bỏ qua event có `value` là `None` hoặc thiếu key `"value"` không đổi.
- `_speed_samples` chỉ được thêm khi `_apply_speed` chạy, nên event bị bỏ qua không ảnh hưởng đến trung bình.
- `reset()` đã xóa `_speed_samples`, nên không cần sửa gì thêm ở đó.
