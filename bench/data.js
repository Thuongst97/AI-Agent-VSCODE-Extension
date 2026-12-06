/**
 * Dữ liệu mẫu cho offline benchmark — mô phỏng tình huống Android Automotive.
 * Thay bằng dữ liệu thật qua --log / --chat để có số chính xác hơn.
 */

// RNG có seed → kết quả lặp lại được
let seed = 42;
const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
const pick = (a) => a[Math.floor(rnd() * a.length)];
const ts = (i) => {
  const s = 3600 * 11 + 40 * 60 + Math.floor(i / 8);
  const hh = String(Math.floor(s / 3600)).padStart(2, '0');
  const mm = String(Math.floor((s % 3600) / 60)).padStart(2, '0');
  const ss = String(s % 60).padStart(2, '0');
  return `12-06 ${hh}:${mm}:${ss}.${String(Math.floor(rnd() * 1000)).padStart(3, '0')}`;
};
const L = (i, lvl, tag, msg, pid = 1234, tid = 1300) => `${ts(i)}  ${pid}  ${tid} ${lvl} ${tag}: ${msg}`;

function noise(n, start = 0) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const k = start + i;
    const r = rnd();
    if (r < 0.35) out.push(L(k, 'D', 'VehicleHal', `onPropertyEvent prop=0x${pick(['11600207', '11400400', '15400500', '11200402'])} areaId=0 value=${Math.floor(rnd() * 120)}`));
    else if (r < 0.5) out.push(L(k, 'I', 'CarAudioService', `setGroupVolume zone=0 group=${Math.floor(rnd() * 4)} index=${Math.floor(rnd() * 30)}`));
    else if (r < 0.6) out.push(L(k, 'I', 'art', `Background concurrent copying GC freed ${Math.floor(rnd() * 90000)}(${Math.floor(rnd() * 9)}MB) AllocSpace objects, 0(0B) LOS objects, 49% free`, 2345, 2350));
    else if (r < 0.7) out.push(L(k, 'I', 'chatty', `uid=1000(system) Binder:1234_3 expire ${Math.floor(rnd() * 40)} lines`));
    else if (r < 0.8) out.push(L(k, 'D', 'CarPropertyService', `getProperty: propId=0x${Math.floor(rnd() * 1e8).toString(16)} areaId=0`));
    else if (r < 0.88) out.push(L(k, 'I', 'ActivityTaskManager', `Displayed com.android.car.carlauncher/.CarLauncher: +${Math.floor(rnd() * 900)}ms`, 900, 950));
    else if (r < 0.94) out.push(L(k, 'V', 'InputDispatcher', `Dropping event because the pointer is not down or we previously dropped the pointer down event.`, 900, 1100));
    else if (r < 0.98) out.push(L(k, 'W', 'CarPowerManagementService', `Delaying state change, listeners pending: ${Math.floor(rnd() * 3)}`));
    else out.push(L(k, 'W', 'BpBinder', `Slow Binder: BpBinder transact took ${Math.floor(rnd() * 900)}ms, interface=android.hardware.automotive.vehicle.IVehicle`));
  }
  return out;
}

function javaCrash() {
  const out = noise(600);
  out.push(L(600, 'E', 'AndroidRuntime', 'FATAL EXCEPTION: main'));
  out.push(L(600, 'E', 'AndroidRuntime', 'Process: com.android.car, PID: 1234'));
  out.push(L(600, 'E', 'AndroidRuntime', 'java.lang.RuntimeException: Unable to start service com.android.car.CarService@3f2a: java.lang.NullPointerException'));
  const frames = ['android.app.ActivityThread.handleCreateService(ActivityThread.java:4672)', 'android.app.ActivityThread.access$1700(ActivityThread.java:247)', 'android.app.ActivityThread$H.handleMessage(ActivityThread.java:2093)', 'android.os.Handler.dispatchMessage(Handler.java:106)', 'android.os.Looper.loopOnce(Looper.java:201)', 'android.os.Looper.loop(Looper.java:288)', 'android.app.ActivityThread.main(ActivityThread.java:7870)', 'java.lang.reflect.Method.invoke(Native Method)', 'com.android.internal.os.RuntimeInit$MethodAndArgsCaller.run(RuntimeInit.java:548)', 'com.android.internal.os.ZygoteInit.main(ZygoteInit.java:1003)'];
  for (let i = 0; i < 30; i++) out.push(L(600, 'E', 'AndroidRuntime', `\tat ${frames[i % frames.length]}`));
  out.push(L(600, 'E', 'AndroidRuntime', 'Caused by: java.lang.NullPointerException: Attempt to invoke virtual method \'int android.hardware.automotive.vehicle.VehiclePropValue.getProp()\' on a null object reference'));
  for (let i = 0; i < 15; i++) out.push(L(600, 'E', 'AndroidRuntime', `\tat com.android.car.hal.PropertyHalService.onHalEvents(PropertyHalService.java:${400 + i})`));
  out.push(...noise(40, 601));
  return out.join('\n');
}

function nativeCrash() {
  const out = noise(300);
  const F = (m) => L(300, 'F', 'DEBUG', m, 3456, 3456);
  out.push(F('*** *** *** *** *** *** *** *** *** *** *** *** *** *** *** ***'));
  out.push(F("Build fingerprint: 'vendor/car_x86_64/generic:14/UP1A/eng.thuong:userdebug/test-keys'"));
  out.push(F('pid: 3456, tid: 3470, name: HwBinder:3456_2  >>> /vendor/bin/hw/android.hardware.automotive.vehicle@V1-default-service <<<'));
  out.push(F('signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr 0x0000000000000018'));
  for (let i = 0; i < 16; i++) out.push(F(`    x${i * 2}  ${Math.floor(rnd() * 1e15).toString(16).padStart(16, '0')}  x${i * 2 + 1}  ${Math.floor(rnd() * 1e15).toString(16).padStart(16, '0')}`));
  out.push(F('backtrace:'));
  for (let i = 0; i < 24; i++) out.push(F(`      #${String(i).padStart(2, '0')} pc ${Math.floor(rnd() * 1e9).toString(16).padStart(16, '0')}  /vendor/lib64/libvhal_impl.so (android::hardware::automotive::vehicle::DefaultVehicleHal::onPropertyChange+${i * 12})`));
  out.push(F('memory map (312 entries):'));
  for (let i = 0; i < 150; i++) out.push(F(`    0000007f${Math.floor(rnd() * 1e8).toString(16)}-0000007f${Math.floor(rnd() * 1e8).toString(16)} r-xp  ${Math.floor(rnd() * 1e5)}  /system/lib64/lib${pick(['c', 'utils', 'binder', 'hidlbase', 'log', 'cutils'])}.so`));
  return out.join('\n');
}

function anr() {
  const out = noise(400);
  out.push(L(400, 'E', 'ActivityManager', 'ANR in com.android.car.media (com.android.car.media/.MediaActivity)', 900, 960));
  out.push(L(400, 'E', 'ActivityManager', 'PID: 5678', 900, 960));
  out.push(L(400, 'E', 'ActivityManager', 'Reason: Input dispatching timed out (Waiting to send non-key event because the touched window has not finished processing certain input events)', 900, 960));
  for (let i = 0; i < 40; i++) out.push(L(400, 'E', 'ActivityManager', `  ${(rnd() * 30).toFixed(1)}% ${1000 + i}/${pick(['system_server', 'surfaceflinger', 'com.android.car.media', 'vehicle-hal', 'audioserver', 'kswapd0'])}: ${(rnd() * 20).toFixed(1)}% user + ${(rnd() * 10).toFixed(1)}% kernel`, 900, 960));
  out.push(...noise(60, 401));
  return out.join('\n');
}

exports.logs = () => [
  { name: 'Java crash (CarService NPE)', text: javaCrash() },
  { name: 'Native crash (VHAL SIGSEGV)', text: nativeCrash() },
  { name: 'ANR (Car media)', text: anr() },
];

// ------------------------------------------------------------ code
function genKotlinFn(name, lines) {
  const body = [];
  body.push(`    fun ${name}(value: CarPropertyValue<*>) {`);
  body.push(`        val propId = value.propertyId`);
  body.push(`        if (!isSupported(propId)) {`);
  body.push(`            Log.w(TAG, "Unsupported property: 0x\${propId.toString(16)}")`);
  body.push(`            return`);
  body.push(`        }`);
  while (body.length < lines - 1) {
    const v = pick(['speed', 'gear', 'fuelLevel', 'hvacTemp', 'doorLock', 'parkingBrake', 'ignition']);
    body.push(...[
      `        val ${v}${body.length} = when (propId) {`,
      `            VehiclePropertyIds.${v.toUpperCase()} -> (value.value as? Float) ?: 0f`,
      `            else -> lastKnown[${body.length % 7}] ?: 0f`,
      `        }`,
      `        _state.update { it.copy(${v} = ${v}${body.length}, timestamp = SystemClock.elapsedRealtime()) }`,
    ]);
  }
  body.push(`    }`);
  return body.join('\n');
}

function bigFile() {
  const parts = [
    'package com.example.car.dashboard',
    '',
    'import android.car.Car',
    'import android.car.VehiclePropertyIds',
    'import android.car.hardware.CarPropertyValue',
    'import android.car.hardware.property.CarPropertyManager',
    'import android.os.SystemClock',
    'import android.util.Log',
    'import kotlinx.coroutines.flow.MutableStateFlow',
    'import kotlinx.coroutines.flow.update',
    '',
    'class VehicleStateRepository(private val car: Car) : CarPropertyManager.CarPropertyEventCallback {',
    '    private val _state = MutableStateFlow(VehicleState())',
    '    private val lastKnown = HashMap<Int, Float>()',
    '',
  ];
  const names = ['subscribeAll', 'unsubscribeAll', 'onPropertyEvent', 'onErrorEvent', 'refreshSpeed', 'refreshGear', 'refreshHvac', 'handleDoorLock', 'handleIgnition', 'applyUnitConversion', 'computeRange', 'logDiagnostics'];
  for (const n of names) parts.push(genKotlinFn(n, n === 'onPropertyEvent' ? 40 : 45 + Math.floor(rnd() * 15)), '');
  parts.push('    companion object { private const val TAG = "VehicleStateRepo" }', '}');
  return parts.join('\n');
}
exports.bigFile = bigFile;

exports.extractFunction = (src, name) => {
  const start = src.indexOf(`fun ${name}(`);
  const lineStart = src.lastIndexOf('\n', start) + 1;
  let depth = 0;
  for (let i = src.indexOf('{', start); i < src.length; i++) {
    if (src[i] === '{') depth++;
    if (src[i] === '}' && --depth === 0) return src.slice(lineStart, i + 1);
  }
  return src.slice(lineStart);
};

// ------------------------------------------------------------ session
exports.session = () => {
  const prompts = [
    'Viết cho anh class VehicleStateRepository đăng ký nhận speed, gear, fuel level từ CarPropertyManager, expose StateFlow.',
    'Thêm xử lý HVAC temperature và door lock vào repository.',
    'Chạy bị crash NullPointerException ở onPropertyEvent khi khởi động, sửa giúp anh.',
    'Giờ thêm unit test cho onPropertyEvent bằng mockk.',
    'Test fail ở case gear = PARK, xem lại giúp.',
    'Refactor tách phần convert đơn vị km/mile ra class riêng.',
    'Thêm debounce 200ms cho speed để UI không giật.',
    'Khi mất kết nối Car service thì reconnect tự động.',
    'Log quá nhiều, giảm log level, chỉ log khi lỗi.',
    'Viết README ngắn mô tả cách dùng repository.',
  ];
  return prompts.map((p, i) => ({
    user: p,
    assistant:
      `Đây là phần cập nhật cho yêu cầu ${i + 1}. Mình đã chỉnh lại logic và giữ nguyên API public.\n\n` +
      '```kotlin\n' + genKotlinFn(`step${i + 1}`, 50 + Math.floor(rnd() * 70)) + '\n```\n\n' +
      'Lưu ý: cần gọi `subscribeAll()` sau khi `Car.createCar()` kết nối xong, và nhớ unsubscribe trong `onDestroy()`.',
  }));
};

exports.sampleSummary = () => `- Goal: build VehicleStateRepository exposing StateFlow<VehicleState> from CarPropertyManager
- Subscribed: speed, gear, fuel level, HVAC temp, door lock
- Fixed NPE in onPropertyEvent: null VehiclePropValue at startup, now guarded with isSupported()
- Unit tests with mockk for onPropertyEvent; gear=PARK case fixed
- Unit conversion (km/mile) moved to UnitConverter class
- Speed debounced 200ms
- Auto-reconnect on Car service disconnect implemented
- Logging reduced to errors only
- Files: VehicleStateRepository.kt, UnitConverter.kt, VehicleStateRepositoryTest.kt
- Constraint: keep public API unchanged
- Status: all tests passing`;

exports.specPairs = () => [
  {
    vi: 'Anh ơi viết giúp em một hàm Kotlin để đọc tốc độ xe từ CarPropertyManager, nếu giá trị null thì trả về 0, đơn vị là km/h, và phải chạy được trên Android 14 nha, không dùng thư viện ngoài.',
    en: 'Task: Kotlin function reading vehicle speed from CarPropertyManager.\nConstraints: Android 14, no external libs.\nExpected behavior: return km/h; null → 0.',
  },
  {
    vi: 'Hàm này đang bị lỗi khi danh sách rỗng thì nó crash, với lại khi có phần tử trùng thì kết quả bị sai, em sửa giúp anh cho đúng, giữ nguyên tên hàm và kiểu trả về nhé.',
    en: 'Task: fix function.\nBugs: crashes on empty list; wrong result with duplicates.\nConstraints: keep function name and return type.',
  },
  {
    vi: 'Viết chương trình đọc file CSV gồm các cột thời gian, tín hiệu CAN ID và giá trị, sau đó lọc ra các message có ID 0x1A0 và tính trung bình giá trị theo từng giây, xuất ra file mới.',
    en: 'Task: read CSV (time, CAN ID, value), filter ID 0x1A0, average value per second, write to new file.',
  },
  {
    vi: 'Refactor đoạn code này cho dễ đọc hơn, tách thành các hàm nhỏ, đặt tên biến rõ ràng hơn, nhưng không được thay đổi hành vi, và thêm kiểm tra null cho các tham số đầu vào.',
    en: 'Task: refactor for readability: split into small functions, clearer names, add null checks on inputs.\nConstraints: no behavior change.',
  },
  {
    vi: 'Em giải thích ngắn gọn rồi sửa giúp anh lỗi ANR này, hình như do gọi binder trên main thread, nên chuyển sang coroutine với Dispatchers.IO được không?',
    en: 'Task: fix ANR caused by binder call on main thread; move it to a coroutine on Dispatchers.IO. Brief explanation.',
  },
];

// ------------------------------------------------------------ chat thật
exports.loadChat = (json) => {
  const d = JSON.parse(json);
  if (Array.isArray(d)) return d.map((t) => ({ user: t.user ?? '', assistant: t.assistant ?? '' }));
  if (Array.isArray(d.requests)) {
    // VS Code "Chat: Export Chat..." (best-effort)
    return d.requests.map((r) => ({
      user: r.message?.text ?? '',
      assistant: (r.response ?? []).map((p) => (typeof p.value === 'string' ? p.value : p.value?.value ?? '')).join(''),
    }));
  }
  throw new Error('Không nhận diện được định dạng chat. Dùng [{user, assistant}] hoặc file export của VS Code.');
};
