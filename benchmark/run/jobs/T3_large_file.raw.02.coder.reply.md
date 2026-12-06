Mình chỉ sửa hàm `fan_speed_for` trong `hvac_controller.py`, các hàm còn lại giữ nguyên:

```python
def fan_speed_for(delta: float, defrost: bool = False) -> int:
    """Fan level from temperature delta (target - current).

    Step table on |delta|: < 1 -> 1, < 3 -> 2, < 6 -> 3, otherwise 4.
    When defrost is active, always returns the maximum level 4.
    """
    if defrost:
        return 4
    d = abs(delta)
    if d < 1:
        return 1
    if d < 3:
        return 2
    if d < 6:
        return 3
    return 4
```

Các thay đổi:
- Thêm tham số `defrost: bool = False` ở cuối danh sách tham số, nên các nơi đang gọi `fan_speed_for(delta)` vẫn chạy bình thường.
- Khi `defrost=True` hàm trả về `4` ngay, bất kể `delta`.
- Bảng bậc dùng `abs(delta)` với các mốc `< 1`, `< 3`, `< 6`, còn lại là `4`. Các giá trị đúng bằng mốc (ví dụ `|delta| = 3`) rơi vào bậc cao hơn.

Lưu ý: bản gốc dùng `int(abs(delta) * 2)` nên có thể trả về `0` khi `|delta| < 0.5` và có thể vượt quá `4` khi `|delta| >= 2`. Bản mới luôn trả về giá trị trong `1..4`, nên quạt không bao giờ tắt (0) với delta nhỏ. Việc này khớp với bảng bạn yêu cầu, nhưng là thay đổi hành vi so với trước. Nếu nơi nào đó đang dựa vào giá trị `0` để tắt quạt thì bạn cần kiểm tra lại.
