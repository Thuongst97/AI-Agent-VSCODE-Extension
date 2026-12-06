Mình chỉ thêm hàm `zone_summary` vào `hvac_controller.py`, các hàm còn lại giữ nguyên. Nên đặt hàm này ở cuối file, ngay sau `zone_names()`, để nó nằm sau `defrost_required` (hàm được gọi lúc chạy nên thứ tự không bắt buộc, nhưng để cuối cho dễ đọc):

```python
def zone_summary(
    outside_temp: float,
    humidity: float,
    setpoints: Dict[str, float],
    current: Dict[str, float],
    eco_mode: bool = False,
) -> List[Tuple[str, float, int]]:
    """Summarize target temperature and fan level for each requested zone.

    Returns a list of (zone, target, fan) sorted by zone name, containing
    only zones present in `setpoints`. A zone missing from `current` is
    treated as already at its target temperature (delta = 0).
    """
    defrost = defrost_required(outside_temp, humidity)
    summary: List[Tuple[str, float, int]] = []
    for zone in sorted(setpoints):
        target = compute_target_temp(zone, outside_temp, setpoints[zone], eco_mode)
        current_temp = current.get(zone, target)
        fan = fan_speed_for(target - current_temp, defrost=defrost)
        summary.append((zone, target, fan))
    return summary
```

Các điểm chính:
- Chỉ duyệt các zone có trong `setpoints`, sắp xếp theo tên zone bằng `sorted(setpoints)`. Zone chỉ có trong `current` bị bỏ qua.
- `target` lấy từ `compute_target_temp(zone, outside_temp, setpoint, eco_mode)`.
- `defrost_required(outside_temp, humidity)` chỉ phụ thuộc vào nhiệt độ ngoài trời và độ ẩm, nên mình tính một lần trước vòng lặp rồi dùng chung cho mọi zone.
- Nếu zone không có trong `current` thì nhiệt độ hiện tại coi như bằng `target`, tức delta = 0. Khi đó `fan_speed_for` trả về `1`, hoặc `4` nếu đang defrost.
- Dùng `Dict`, `List`, `Tuple` từ `typing` đã import sẵn ở đầu file, nên không cần thêm import.

Ví dụ:

```python
zone_summary(
    outside_temp=25.0,
    humidity=50.0,
    setpoints={"rear_left": 22.0, "driver": 22.0},
    current={"driver": 20.0},
)
# -> [("driver", 21.7, 2), ("rear_left", 22.2, 1)]
```

Lưu ý: `target` đã được kẹp trong `[MIN_TEMP, MAX_TEMP]` và làm tròn 1 chữ số bởi `compute_target_temp`, nên `target - current` phản ánh đúng giá trị target trả về, không phải giá trị chưa kẹp.
