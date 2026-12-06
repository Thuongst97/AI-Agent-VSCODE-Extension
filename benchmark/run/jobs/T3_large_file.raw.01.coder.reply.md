Mình chỉ sửa hàm `compute_target_temp` trong `hvac_controller.py`, các hàm còn lại giữ nguyên:

```python
def compute_target_temp(
    zone: str,
    outside_temp: float,
    user_setpoint: float,
    eco_mode: bool = False,
) -> float:
    """Target cabin temperature for a zone.

    Compensates for outside temperature: hot outside -> aim slightly lower,
    cold outside -> aim slightly higher. Rear zones get +0.5C.
    In eco mode, an extra +1.0C is added after the outside and zone
    compensation. The result is clamped to [MIN_TEMP, MAX_TEMP] and
    rounded to 1 decimal place.
    """
    comp = (22.0 - outside_temp) * 0.1
    target = user_setpoint + comp
    if zone.startswith("rear"):
        target += 0.5
    if eco_mode:
        target += 1.0
    target = max(MIN_TEMP, min(MAX_TEMP, target))
    return round(target, 1)
```

Các thay đổi:
- Thêm tham số `eco_mode: bool = False` ở cuối danh sách tham số, nên các nơi đang gọi hàm với 3 tham số vẫn chạy bình thường.
- Khi `eco_mode` bật, cộng thêm `1.0` sau khi đã tính bù nhiệt ngoài trời và bù zone sau.
- Kết quả được kẹp trong `[MIN_TEMP, MAX_TEMP]` rồi mới làm tròn 1 chữ số.

Lưu ý: bản gốc không kẹp giá trị, nên với `eco_mode=False` kết quả giờ cũng bị kẹp trong `[16.0, 30.0]`. Ví dụ, ngoài trời rất nóng hoặc rất lạnh trước đây có thể ra giá trị nằm ngoài khoảng này, giờ sẽ bị giới hạn lại. Việc này khớp với yêu cầu của bạn, nhưng đây là thay đổi hành vi so với trước.
