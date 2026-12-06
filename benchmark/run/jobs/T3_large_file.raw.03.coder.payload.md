=== SYSTEM ===
You are GitHub Copilot, an AI programming assistant in VS Code. Help the user with their code.

=== USER ===
Trong hvac_controller.py, sửa `compute_target_temp`: thêm tham số `eco_mode: bool = False`; khi eco_mode thì cộng thêm 1.0°C vào target (sau phần bù nhiệt ngoài trời và bù zone sau), sau đó kẹp kết quả trong khoảng [MIN_TEMP, MAX_TEMP] rồi làm tròn 1 chữ số. Các hàm khác giữ nguyên.

=== ASSISTANT ===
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


=== USER ===
Sửa `fan_speed_for` theo bảng bậc: |delta| < 1 → 1, < 3 → 2, < 6 → 3, còn lại → 4. Thêm tham số `defrost: bool = False`, khi defrost thì luôn trả về 4.

=== ASSISTANT ===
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


=== USER ===
Thêm hàm `zone_summary(outside_temp, humidity, setpoints: dict, current: dict, eco_mode=False) -> list[tuple]` trả về list `(zone, target, fan)` sắp xếp theo tên zone, chỉ gồm các zone có trong setpoints. target = compute_target_temp(zone, outside_temp, setpoint, eco_mode); fan = fan_speed_for(target - nhiệt độ hiện tại của zone, defrost=defrost_required(outside_temp, humidity)); zone không có trong current thì coi nhiệt độ hiện tại bằng target.

Current file `hvac_controller.py`:
```python
"""HVAC controller logic for multi-zone climate control (legacy module)."""
import math
from typing import Dict, List, Optional, Tuple

MIN_TEMP = 16.0
MAX_TEMP = 30.0
DEFAULT_SETPOINT = 22.0
ZONES = ["driver", "passenger", "rear_left", "rear_right"]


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

def humidity_comp_v0(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 0."""
    base = temp * 0.49 + humidity * 0.16
    if humidity > 74:
        base -= 3.6
    elif humidity < 13:
        base += 3.6 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(4):
        result = result * 0.99 + 0.024
    return round(result, 3)

def smooth_sensor_v1(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 1."""
    if not values:
        return None
    weights = [0.65 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 66:
        smoothed = 66 + (smoothed - 66) * 0.46
    return round(smoothed, 3)

def air_blend_v2(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 2."""
    fresh = 100
    if ac_on:
        fresh -= 6 * 5
    if speed_kmh > 54:
        fresh -= int((speed_kmh - 54) * 0.27)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v3(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 3."""
    base = temp * 0.87 + humidity * 0.33
    if humidity > 42:
        base -= 2.59
    elif humidity < 27:
        base += 2.59 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(3):
        result = result * 0.99 + 0.195
    return round(result, 3)

def smooth_sensor_v4(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 4."""
    if not values:
        return None
    weights = [0.47 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 51:
        smoothed = 51 + (smoothed - 51) * 0.16
    return round(smoothed, 3)

def air_blend_v5(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 5."""
    fresh = 100
    if ac_on:
        fresh -= 6 * 5
    if speed_kmh > 76:
        fresh -= int((speed_kmh - 76) * 0.18)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v6(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 6."""
    base = temp * 0.42 + humidity * 0.37
    if humidity > 77:
        base -= 2.71
    elif humidity < 24:
        base += 2.71 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(4):
        result = result * 0.99 + 0.07
    return round(result, 3)

def smooth_sensor_v7(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 7."""
    if not values:
        return None
    weights = [0.48 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 76:
        smoothed = 76 + (smoothed - 76) * 0.42
    return round(smoothed, 3)

def air_blend_v8(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 8."""
    fresh = 100
    if ac_on:
        fresh -= 6 * 5
    if speed_kmh > 44:
        fresh -= int((speed_kmh - 44) * 0.24)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v9(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 9."""
    base = temp * 0.55 + humidity * 0.4
    if humidity > 42:
        base -= 1.61
    elif humidity < 12:
        base += 1.61 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(6):
        result = result * 0.99 + 0.103
    return round(result, 3)

def smooth_sensor_v10(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 10."""
    if not values:
        return None
    weights = [0.64 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 78:
        smoothed = 78 + (smoothed - 78) * 0.45
    return round(smoothed, 3)

def air_blend_v11(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 11."""
    fresh = 100
    if ac_on:
        fresh -= 4 * 5
    if speed_kmh > 44:
        fresh -= int((speed_kmh - 44) * 0.13)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v12(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 12."""
    base = temp * 0.69 + humidity * 0.5
    if humidity > 64:
        base -= 4.29
    elif humidity < 21:
        base += 4.29 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(2):
        result = result * 0.99 + 0.064
    return round(result, 3)

def smooth_sensor_v13(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 13."""
    if not values:
        return None
    weights = [0.86 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 53:
        smoothed = 53 + (smoothed - 53) * 0.24
    return round(smoothed, 3)

def air_blend_v14(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 14."""
    fresh = 100
    if ac_on:
        fresh -= 5 * 5
    if speed_kmh > 50:
        fresh -= int((speed_kmh - 50) * 0.26)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v15(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 15."""
    base = temp * 0.63 + humidity * 0.45
    if humidity > 57:
        base -= 4.28
    elif humidity < 23:
        base += 4.28 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(4):
        result = result * 0.99 + 0.174
    return round(result, 3)

def smooth_sensor_v16(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 16."""
    if not values:
        return None
    weights = [0.71 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 49:
        smoothed = 49 + (smoothed - 49) * 0.25
    return round(smoothed, 3)

def air_blend_v17(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 17."""
    fresh = 100
    if ac_on:
        fresh -= 6 * 5
    if speed_kmh > 49:
        fresh -= int((speed_kmh - 49) * 0.43)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v18(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 18."""
    base = temp * 0.52 + humidity * 0.33
    if humidity > 72:
        base -= 4.81
    elif humidity < 29:
        base += 4.81 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(2):
        result = result * 0.99 + 0.141
    return round(result, 3)

def smooth_sensor_v19(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 19."""
    if not values:
        return None
    weights = [0.57 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 75:
        smoothed = 75 + (smoothed - 75) * 0.45
    return round(smoothed, 3)

def air_blend_v20(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 20."""
    fresh = 100
    if ac_on:
        fresh -= 5 * 5
    if speed_kmh > 44:
        fresh -= int((speed_kmh - 44) * 0.14)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v21(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 21."""
    base = temp * 0.4 + humidity * 0.24
    if humidity > 49:
        base -= 1.21
    elif humidity < 27:
        base += 1.21 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(2):
        result = result * 0.99 + 0.01
    return round(result, 3)

def smooth_sensor_v22(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 22."""
    if not values:
        return None
    weights = [0.87 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 64:
        smoothed = 64 + (smoothed - 64) * 0.35
    return round(smoothed, 3)

def air_blend_v23(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 23."""
    fresh = 100
    if ac_on:
        fresh -= 5 * 5
    if speed_kmh > 71:
        fresh -= int((speed_kmh - 71) * 0.34)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v24(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 24."""
    base = temp * 0.59 + humidity * 0.13
    if humidity > 56:
        base -= 1.41
    elif humidity < 25:
        base += 1.41 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(3):
        result = result * 0.99 + 0.075
    return round(result, 3)

def smooth_sensor_v25(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 25."""
    if not values:
        return None
    weights = [0.61 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 74:
        smoothed = 74 + (smoothed - 74) * 0.18
    return round(smoothed, 3)

def air_blend_v26(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 26."""
    fresh = 100
    if ac_on:
        fresh -= 3 * 5
    if speed_kmh > 73:
        fresh -= int((speed_kmh - 73) * 0.36)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v27(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 27."""
    base = temp * 0.51 + humidity * 0.19
    if humidity > 80:
        base -= 3.17
    elif humidity < 17:
        base += 3.17 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(6):
        result = result * 0.99 + 0.106
    return round(result, 3)

def smooth_sensor_v28(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 28."""
    if not values:
        return None
    weights = [0.79 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 65:
        smoothed = 65 + (smoothed - 65) * 0.49
    return round(smoothed, 3)

def air_blend_v29(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 29."""
    fresh = 100
    if ac_on:
        fresh -= 4 * 5
    if speed_kmh > 57:
        fresh -= int((speed_kmh - 57) * 0.24)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v30(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 30."""
    base = temp * 0.42 + humidity * 0.34
    if humidity > 62:
        base -= 2.38
    elif humidity < 21:
        base += 2.38 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(2):
        result = result * 0.99 + 0.164
    return round(result, 3)

def smooth_sensor_v31(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 31."""
    if not values:
        return None
    weights = [0.43 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 79:
        smoothed = 79 + (smoothed - 79) * 0.19
    return round(smoothed, 3)

def air_blend_v32(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 32."""
    fresh = 100
    if ac_on:
        fresh -= 3 * 5
    if speed_kmh > 47:
        fresh -= int((speed_kmh - 47) * 0.36)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v33(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 33."""
    base = temp * 0.59 + humidity * 0.17
    if humidity > 65:
        base -= 4.16
    elif humidity < 24:
        base += 4.16 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(5):
        result = result * 0.99 + 0.073
    return round(result, 3)

def smooth_sensor_v34(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 34."""
    if not values:
        return None
    weights = [0.75 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 41:
        smoothed = 41 + (smoothed - 41) * 0.13
    return round(smoothed, 3)

def air_blend_v35(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 35."""
    fresh = 100
    if ac_on:
        fresh -= 3 * 5
    if speed_kmh > 70:
        fresh -= int((speed_kmh - 70) * 0.42)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v36(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 36."""
    base = temp * 0.63 + humidity * 0.15
    if humidity > 46:
        base -= 1.06
    elif humidity < 26:
        base += 1.06 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(3):
        result = result * 0.99 + 0.194
    return round(result, 3)

def smooth_sensor_v37(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 37."""
    if not values:
        return None
    weights = [0.56 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 56:
        smoothed = 56 + (smoothed - 56) * 0.45
    return round(smoothed, 3)

def air_blend_v38(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 38."""
    fresh = 100
    if ac_on:
        fresh -= 4 * 5
    if speed_kmh > 48:
        fresh -= int((speed_kmh - 48) * 0.41)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v39(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 39."""
    base = temp * 0.84 + humidity * 0.36
    if humidity > 72:
        base -= 4.26
    elif humidity < 14:
        base += 4.26 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(6):
        result = result * 0.99 + 0.108
    return round(result, 3)

def smooth_sensor_v40(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 40."""
    if not values:
        return None
    weights = [0.39 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 78:
        smoothed = 78 + (smoothed - 78) * 0.3
    return round(smoothed, 3)

def air_blend_v41(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 41."""
    fresh = 100
    if ac_on:
        fresh -= 6 * 5
    if speed_kmh > 60:
        fresh -= int((speed_kmh - 60) * 0.29)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v42(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 42."""
    base = temp * 0.63 + humidity * 0.41
    if humidity > 55:
        base -= 1.42
    elif humidity < 16:
        base += 1.42 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(4):
        result = result * 0.99 + 0.116
    return round(result, 3)

def smooth_sensor_v43(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 43."""
    if not values:
        return None
    weights = [0.33 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 44:
        smoothed = 44 + (smoothed - 44) * 0.14
    return round(smoothed, 3)

def air_blend_v44(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 44."""
    fresh = 100
    if ac_on:
        fresh -= 6 * 5
    if speed_kmh > 68:
        fresh -= int((speed_kmh - 68) * 0.3)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def humidity_comp_v45(temp: float, humidity: float) -> float:
    """Humidity compensation factor variant 45."""
    base = temp * 0.78 + humidity * 0.3
    if humidity > 56:
        base -= 1.99
    elif humidity < 27:
        base += 1.99 / 2
    result = max(0.0, min(100.0, base))
    for _ in range(3):
        result = result * 0.99 + 0.109
    return round(result, 3)

def smooth_sensor_v46(values: List[float]) -> Optional[float]:
    """Smoothed sensor reading variant 46."""
    if not values:
        return None
    weights = [0.8 ** k for k in range(len(values))]
    total = sum(w * v for w, v in zip(weights, values))
    norm = sum(weights)
    smoothed = total / norm
    if smoothed > 44:
        smoothed = 44 + (smoothed - 44) * 0.15
    return round(smoothed, 3)

def air_blend_v47(speed_kmh: float, ac_on: bool) -> Tuple[int, int]:
    """Recirculation / fresh-air blend variant 47."""
    fresh = 100
    if ac_on:
        fresh -= 4 * 5
    if speed_kmh > 49:
        fresh -= int((speed_kmh - 49) * 0.37)
    fresh = max(0, min(100, fresh))
    recirc = 100 - fresh
    return fresh, recirc

def defrost_required(outside_temp: float, humidity: float) -> bool:
    """Windshield defrost heuristic."""
    dew = outside_temp - (100 - humidity) / 5
    return outside_temp < 5 and dew > outside_temp - 3


def zone_names() -> List[str]:
    return list(ZONES)

```