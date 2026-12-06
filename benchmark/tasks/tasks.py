"""Task definitions: prompts (Vietnamese, as a real user would write), starter files, focus functions."""
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))


def _read(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


def _logcat_with_traceback(seed=11, n=520):
    rnd = random.Random(seed)
    out = []
    def L(i, lvl, tag, msg, pid=2210, tid=2231):
        s = 11 * 3600 + 40 * 60 + i // 6
        return f"12-06 {s//3600:02d}:{s%3600//60:02d}:{s%60:02d}.{rnd.randint(0,999):03d}  {pid}  {tid} {lvl} {tag}: {msg}"
    for i in range(n):
        r = rnd.random()
        if r < 0.35:
            out.append(L(i, "D", "PyVehicleService", f"event {{'prop': '{rnd.choice(['SPEED','GEAR','FUEL','HVAC_TEMP'])}', 'value': {rnd.randint(0,120)}}}"))
        elif r < 0.5:
            out.append(L(i, "I", "CarAudioService", f"setGroupVolume zone=0 group={rnd.randint(0,3)} index={rnd.randint(0,30)}", 1234, 1300))
        elif r < 0.62:
            out.append(L(i, "I", "art", f"Background concurrent copying GC freed {rnd.randint(1000,90000)}({rnd.randint(1,9)}MB) AllocSpace objects, 0(0B) LOS objects, 49% free", 2345, 2350))
        elif r < 0.72:
            out.append(L(i, "I", "chatty", f"uid=1000(system) Binder:1234_3 expire {rnd.randint(1,40)} lines", 1234, 1300))
        elif r < 0.82:
            out.append(L(i, "D", "CarPropertyService", f"getProperty: propId=0x{rnd.randint(0, 10**8):x} areaId=0", 1234, 1300))
        elif r < 0.9:
            out.append(L(i, "V", "InputDispatcher", "Dropping event because the pointer is not down or we previously dropped the pointer down event.", 900, 1100))
        elif r < 0.96:
            out.append(L(i, "I", "PyVehicleService", f"dashboard refresh ok, {rnd.randint(1,7)} props updated"))
        else:
            out.append(L(i, "W", "BpBinder", f"Slow Binder: BpBinder transact took {rnd.randint(100,900)}ms, interface=android.hardware.automotive.vehicle.IVehicle", 1234, 1300))
    i = n
    out.append(L(i, "D", "PyVehicleService", "event {'prop': 'SPEED', 'value': None}"))
    tb = [
        "Unhandled exception in event loop",
        "Traceback (most recent call last):",
        '  File "/vendor/app/dashboard/service.py", line 88, in _on_hal_event',
        "    self.tracker.handle(evt)",
        '  File "/vendor/app/dashboard/vehicle_state.py", line 57, in handle',
        '    handler(event["value"])',
        '  File "/vendor/app/dashboard/vehicle_state.py", line 78, in _apply_speed',
        "    self.state.speed_kmh = round(value * 3.6, 1)",
        "TypeError: unsupported operand type(s) for *: 'NoneType' and 'float'",
    ]
    for t in tb:
        out.append(L(i, "E", "PyVehicleService", t))
    out.append(L(i + 1, "I", "ActivityManager", "Process com.example.dashboard (pid 2210) has died: fore TOP", 900, 960))
    for j in range(30):
        out.append(L(i + 2 + j, "D", "VehicleHal", f"onPropertyEvent prop=0x11600207 areaId=0 value={rnd.randint(0,120)}", 1234, 1300))
    return "\n".join(out)


TASKS = {
    "T1_can_parser": {
        "title": "CAN log parser (build mới, 4 lượt)",
        "file": "can_log.py",
        "starter": "",
        "turns": [
            {"prompt": "Viết module Python `can_log.py` để parse log candump. Mỗi dòng có dạng `(1701234567.123456) can0 1A0#DEADBEEF` (timestamp trong ngoặc, tên kênh, CAN ID hex, dấu #, data hex). "
                       "Cần dataclass `Frame(ts: float, channel: str, can_id: int, data: bytes, is_extended: bool = False, is_fd: bool = False)`, "
                       "hàm `parse_line(line) -> Frame | None` (bỏ khoảng trắng đầu cuối, chấp nhận hex chữ thường, data có thể rỗng `1A0#`; dòng sai định dạng, timestamp không phải số, ID không phải hex, data số ký tự lẻ hoặc data quá 8 byte thì trả về None), "
                       "và `parse_file(lines) -> list[Frame]` bỏ qua dòng lỗi, giữ thứ tự."},
            {"prompt": "Thêm hàm `stats(frames) -> dict` trả về dict theo can_id, mỗi giá trị là `{'count', 'avg_period_ms', 'min_dlc', 'max_dlc'}`. "
                       "avg_period_ms là trung bình khoảng cách giữa các frame liên tiếp cùng ID (sắp theo timestamp), đơn vị ms, làm tròn 3 chữ số, None nếu chỉ có 1 frame. dlc là số byte data. Danh sách rỗng trả về {}."},
            {"prompt": "Hỗ trợ thêm CAN FD và extended ID. CAN FD có dạng `1A0##1DEADBEEF`: sau `##` là 1 ký tự hex flag rồi mới đến data, data tối đa 64 byte, đặt is_fd=True; thiếu ký tự flag thì không hợp lệ. "
                       "ID 3 ký tự hex là standard (tối đa 0x7FF), ID 8 ký tự hex là extended (tối đa 0x1FFFFFFF, is_extended=True); ID độ dài khác hoặc vượt giới hạn thì trả về None."},
            {"prompt": "Thêm `filter_by_id(frames, ids, mask=None) -> list[Frame]`: không có mask thì giữ frame có can_id nằm trong ids; có mask thì giữ frame nếu `(can_id & mask) == (id & mask)` với một id bất kỳ trong ids. Giữ thứ tự, không sửa list đầu vào, ids có thể là list hoặc set."},
        ],
    },
    "T2_bugfix_logcat": {
        "title": "Sửa bug kèm logcat 560 dòng (2 lượt)",
        "file": "vehicle_state.py",
        "starter": _read("vehicle_state.py"),
        "turns": [
            {"prompt": "Service dashboard bị crash, logcat bên dưới. Sửa giúp anh: event có value là None (hoặc dict thiếu key \"value\") thì bỏ qua — handle() trả về False, không crash, không thay đổi state, không tính vào event_count và history. Áp dụng cho mọi prop.\n```\n" + _logcat_with_traceback() + "\n```",
             "focus": ["handle"]},
            {"prompt": "QA báo thêm 2 bug: 1) gear value 4 phải hiển thị 'D' nhưng đang ra 'R'. 2) average_speed() sai: có 3 event SPEED (10, 20, 30 m/s → 36/72/108 km/h) xen kẽ với event GEAR và FUEL, kết quả đúng phải là 72.0 nhưng đang ra 43.2. Sửa giúp anh.",
             "focus": ["average_speed", "GEAR_MAP"]},
        ],
    },
    "T3_large_file": {
        "title": "Sửa file lớn 596 dòng (3 lượt)",
        "file": "hvac_controller.py",
        "starter": _read("hvac_controller.py"),
        "turns": [
            {"prompt": "Trong hvac_controller.py, sửa `compute_target_temp`: thêm tham số `eco_mode: bool = False`; khi eco_mode thì cộng thêm 1.0°C vào target (sau phần bù nhiệt ngoài trời và bù zone sau), sau đó kẹp kết quả trong khoảng [MIN_TEMP, MAX_TEMP] rồi làm tròn 1 chữ số. Các hàm khác giữ nguyên.",
             "focus": ["compute_target_temp"]},
            {"prompt": "Sửa `fan_speed_for` theo bảng bậc: |delta| < 1 → 1, < 3 → 2, < 6 → 3, còn lại → 4. Thêm tham số `defrost: bool = False`, khi defrost thì luôn trả về 4.",
             "focus": ["fan_speed_for"]},
            {"prompt": "Thêm hàm `zone_summary(outside_temp, humidity, setpoints: dict, current: dict, eco_mode=False) -> list[tuple]` trả về list `(zone, target, fan)` sắp xếp theo tên zone, chỉ gồm các zone có trong setpoints. "
                       "target = compute_target_temp(zone, outside_temp, setpoint, eco_mode); fan = fan_speed_for(target - nhiệt độ hiện tại của zone, defrost=defrost_required(outside_temp, humidity)); zone không có trong current thì coi nhiệt độ hiện tại bằng target.",
             "focus": ["compute_target_temp", "fan_speed_for", "defrost_required"]},
        ],
    },
    "T4_someip": {
        "title": "SOME/IP serializer (build mới, 3 lượt)",
        "file": "someip.py",
        "starter": "",
        "turns": [
            {"prompt": "Viết module `someip.py`: dataclass `SomeIpHeader(service_id, method_id, length, client_id, session_id, protocol_version=1, interface_version=1, message_type=0, return_code=0)`. "
                       "Hàm `serialize_header(h) -> bytes` ra đúng 16 byte big-endian theo thứ tự: service_id (2B), method_id (2B), length (4B), client_id (2B), session_id (2B), protocol_version, interface_version, message_type, return_code (mỗi cái 1B); giá trị vượt phạm vi thì raise ValueError. "
                       "Hàm `deserialize_header(data) -> SomeIpHeader` đọc 16 byte đầu (bỏ qua byte thừa), thiếu byte thì raise ValueError."},
            {"prompt": "Thêm `build_message(service_id, method_id, client_id, session_id, payload: bytes, message_type=0, interface_version=1) -> bytes` (length = 8 + len(payload), protocol_version = 1, return_code = 0, header + payload) "
                       "và `parse_message(data) -> (SomeIpHeader, bytes)`: raise ValueError nếu ngắn hơn 16 byte, nếu trường length khác len(data) - 8, hoặc protocol_version khác 1."},
            {"prompt": "Thêm `encode_tlv(items: list[tuple[int, bytes]]) -> bytes` và `decode_tlv(data) -> list[tuple[int, bytes]]`. Mỗi phần tử: tag 2 byte big-endian, length 2 byte big-endian, rồi value. "
                       "Tag ngoài 0..0xFFFF hoặc value dài hơn 0xFFFF thì raise ValueError; khi decode mà dữ liệu bị cụt thì raise ValueError; input rỗng trả về list rỗng."},
        ],
    },
    "T5_long_session": {
        "title": "Phiên dài 8 lượt (signal monitor)",
        "file": "signal_monitor.py",
        "starter": "",
        "turns": [
            {"prompt": "Viết `signal_monitor.py` có class `SignalMonitor(window: int)` lưu `window` giá trị gần nhất (window < 1 thì raise ValueError). Có `add(value)`, `values()` trả list các giá trị hiện có (cũ → mới), `mean()` trả None nếu rỗng."},
            {"prompt": "Thêm `min()` và `max()` trên các giá trị trong window, trả None nếu rỗng."},
            {"prompt": "Thêm `set_threshold(low, high)`. Từ giờ `add()` trả về 'HIGH' nếu value > high, 'LOW' nếu value < low, còn lại None. Chưa set threshold thì luôn trả về None."},
            {"prompt": "Thêm hysteresis: `set_threshold(low, high, hysteresis=0.0)`. Sau khi đã báo 'HIGH' thì không báo 'HIGH' nữa cho đến khi có giá trị < high - hysteresis (lúc đó mới cho phép báo lại). Tương tự sau 'LOW' thì không báo 'LOW' nữa cho đến khi có giá trị > low + hysteresis."},
            {"prompt": "Cho `add(value, ts=None)` nhận thêm timestamp (giây, tuỳ chọn). Thêm `is_stale(now, timeout) -> bool`: True nếu chưa từng có mẫu nào kèm ts, hoặc now - ts mới nhất > timeout. Mẫu không có ts thì không cập nhật ts mới nhất."},
            {"prompt": "Thêm `rate_of_change()`: dùng các mẫu trong window có ts, trả (value cuối - value đầu) / (ts cuối - ts đầu) theo giây; None nếu ít hơn 2 mẫu có ts hoặc chênh lệch ts bằng 0."},
            {"prompt": "Thêm `reset()`: xoá hết giá trị, trạng thái cảnh báo và ts, nhưng giữ window và threshold."},
            {"prompt": "Thêm `to_dict()` trả về dict với các key 'window', 'count', 'mean', 'min', 'max', 'last_alert'; last_alert là cảnh báo khác None gần nhất mà add() đã trả về kể từ lần reset cuối (None nếu chưa có)."},
        ],
    },
}
