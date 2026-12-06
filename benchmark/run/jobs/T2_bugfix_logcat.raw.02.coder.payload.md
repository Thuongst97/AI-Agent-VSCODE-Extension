=== SYSTEM ===
You are GitHub Copilot, an AI programming assistant in VS Code. Help the user with their code.

=== USER ===
Service dashboard bị crash, logcat bên dưới. Sửa giúp anh: event có value là None (hoặc dict thiếu key "value") thì bỏ qua — handle() trả về False, không crash, không thay đổi state, không tính vào event_count và history. Áp dụng cho mọi prop.
```
12-06 11:40:00.520  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=14
12-06 11:40:00.194  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:00.628  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 80}
12-06 11:40:00.457  1234  1300 D CarPropertyService: getProperty: propId=0xc0c3cc areaId=0
12-06 11:40:00.829  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 68}
12-06 11:40:00.649  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:01.669  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 57}
12-06 11:40:01.161  1234  1300 D CarPropertyService: getProperty: propId=0x5335869 areaId=0
12-06 11:40:01.064  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 34 lines
12-06 11:40:01.247  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 112}
12-06 11:40:01.451  2345  2350 I art: Background concurrent copying GC freed 61808(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:01.239  2345  2350 I art: Background concurrent copying GC freed 26601(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:02.004  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 32 lines
12-06 11:40:02.670  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 30 lines
12-06 11:40:02.260  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 90}
12-06 11:40:02.295  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 65}
12-06 11:40:02.110  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 51}
12-06 11:40:02.395  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:03.701  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 108}
12-06 11:40:03.932  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 118}
12-06 11:40:03.406  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 90}
12-06 11:40:03.691  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=24
12-06 11:40:03.340  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 39}
12-06 11:40:03.944  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 97}
12-06 11:40:04.103  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 90}
12-06 11:40:04.498  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 102}
12-06 11:40:04.521  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 57}
12-06 11:40:04.659  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 53}
12-06 11:40:04.217  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=13
12-06 11:40:04.020  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 113}
12-06 11:40:05.616  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 109}
12-06 11:40:05.043  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 7 lines
12-06 11:40:05.452  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 318ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:05.303  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 106}
12-06 11:40:05.213  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=2
12-06 11:40:05.615  2345  2350 I art: Background concurrent copying GC freed 32852(1MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:06.982  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=4
12-06 11:40:06.887  2345  2350 I art: Background concurrent copying GC freed 76310(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:06.930  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=9
12-06 11:40:06.194  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 92}
12-06 11:40:06.972  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 87}
12-06 11:40:06.080  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=19
12-06 11:40:07.039  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=3
12-06 11:40:07.757  2345  2350 I art: Background concurrent copying GC freed 34446(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:07.430  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 17 lines
12-06 11:40:07.610  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:07.737  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=29
12-06 11:40:07.233  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 229ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:08.217  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=8
12-06 11:40:08.766  2210  2231 I PyVehicleService: dashboard refresh ok, 2 props updated
12-06 11:40:08.456  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 52}
12-06 11:40:08.288  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 22}
12-06 11:40:08.370  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=2
12-06 11:40:08.672  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 42}
12-06 11:40:09.598  1234  1300 D CarPropertyService: getProperty: propId=0x42cee56 areaId=0
12-06 11:40:09.035  2210  2231 I PyVehicleService: dashboard refresh ok, 5 props updated
12-06 11:40:09.932  2210  2231 I PyVehicleService: dashboard refresh ok, 4 props updated
12-06 11:40:09.034  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=30
12-06 11:40:09.068  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 61}
12-06 11:40:09.139  1234  1300 D CarPropertyService: getProperty: propId=0x28d1dcc areaId=0
12-06 11:40:10.463  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 177ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:10.812  2345  2350 I art: Background concurrent copying GC freed 6828(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:10.360  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 449ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:10.079  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 115}
12-06 11:40:10.427  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:10.884  2210  2231 I PyVehicleService: dashboard refresh ok, 1 props updated
12-06 11:40:11.678  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=19
12-06 11:40:11.073  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=19
12-06 11:40:11.900  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 32}
12-06 11:40:11.956  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=12
12-06 11:40:11.468  1234  1300 D CarPropertyService: getProperty: propId=0x4a5ca9f areaId=0
12-06 11:40:11.768  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=16
12-06 11:40:12.492  2345  2350 I art: Background concurrent copying GC freed 41663(2MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:12.798  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 63}
12-06 11:40:12.917  2345  2350 I art: Background concurrent copying GC freed 64739(5MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:12.694  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 18}
12-06 11:40:12.771  2345  2350 I art: Background concurrent copying GC freed 68947(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:12.952  2210  2231 I PyVehicleService: dashboard refresh ok, 6 props updated
12-06 11:40:13.414  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=10
12-06 11:40:13.649  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 13 lines
12-06 11:40:13.219  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=28
12-06 11:40:13.139  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=6
12-06 11:40:13.917  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 107}
12-06 11:40:13.728  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:14.173  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 105}
12-06 11:40:14.947  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 35}
12-06 11:40:14.640  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 48}
12-06 11:40:14.733  2345  2350 I art: Background concurrent copying GC freed 89099(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:14.639  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:14.032  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=26
12-06 11:40:15.725  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 86}
12-06 11:40:15.664  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 39}
12-06 11:40:15.656  1234  1300 D CarPropertyService: getProperty: propId=0x27253f areaId=0
12-06 11:40:15.025  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 24}
12-06 11:40:15.243  1234  1300 D CarPropertyService: getProperty: propId=0x2219ce0 areaId=0
12-06 11:40:15.644  1234  1300 D CarPropertyService: getProperty: propId=0x60236c areaId=0
12-06 11:40:16.548  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 80}
12-06 11:40:16.981  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 24 lines
12-06 11:40:16.843  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 25}
12-06 11:40:16.011  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=22
12-06 11:40:16.731  1234  1300 D CarPropertyService: getProperty: propId=0x4475ea9 areaId=0
12-06 11:40:16.797  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 34}
12-06 11:40:17.869  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 50}
12-06 11:40:17.089  1234  1300 D CarPropertyService: getProperty: propId=0x1ca980b areaId=0
12-06 11:40:17.461  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=4
12-06 11:40:17.563  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=12
12-06 11:40:17.474  2345  2350 I art: Background concurrent copying GC freed 66883(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:17.739  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 12}
12-06 11:40:18.817  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:18.218  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 8 lines
12-06 11:40:18.317  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 11}
12-06 11:40:18.931  2345  2350 I art: Background concurrent copying GC freed 42994(5MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:18.356  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 2 lines
12-06 11:40:18.350  2345  2350 I art: Background concurrent copying GC freed 5867(8MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:19.941  2345  2350 I art: Background concurrent copying GC freed 37078(8MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:19.819  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 54}
12-06 11:40:19.806  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 87}
12-06 11:40:19.152  2210  2231 I PyVehicleService: dashboard refresh ok, 4 props updated
12-06 11:40:19.530  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 840ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:19.705  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:20.971  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=18
12-06 11:40:20.449  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 15 lines
12-06 11:40:20.654  2345  2350 I art: Background concurrent copying GC freed 39033(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:20.687  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 39}
12-06 11:40:20.871  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=9
12-06 11:40:20.509  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 73}
12-06 11:40:21.005  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 64}
12-06 11:40:21.992  2345  2350 I art: Background concurrent copying GC freed 4637(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:21.820  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 69}
12-06 11:40:21.502  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 224ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:21.953  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 8}
12-06 11:40:21.275  2345  2350 I art: Background concurrent copying GC freed 55234(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:22.347  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 16}
12-06 11:40:22.324  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=16
12-06 11:40:22.030  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 79}
12-06 11:40:22.718  2210  2231 I PyVehicleService: dashboard refresh ok, 2 props updated
12-06 11:40:22.036  1234  1300 D CarPropertyService: getProperty: propId=0x2eaa65 areaId=0
12-06 11:40:22.703  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 1}
12-06 11:40:23.634  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 31}
12-06 11:40:23.596  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=23
12-06 11:40:23.202  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 91}
12-06 11:40:23.023  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 28 lines
12-06 11:40:23.542  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=26
12-06 11:40:23.884  2345  2350 I art: Background concurrent copying GC freed 71540(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:24.542  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 14 lines
12-06 11:40:24.936  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 29}
12-06 11:40:24.924  1234  1300 D CarPropertyService: getProperty: propId=0x2c7e050 areaId=0
12-06 11:40:24.944  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 114}
12-06 11:40:24.099  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 113}
12-06 11:40:24.744  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 16}
12-06 11:40:25.445  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 12}
12-06 11:40:25.431  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:25.412  2345  2350 I art: Background concurrent copying GC freed 17515(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:25.098  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 2 lines
12-06 11:40:25.840  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 116}
12-06 11:40:25.721  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 218ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:26.702  2345  2350 I art: Background concurrent copying GC freed 46022(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:26.822  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:26.038  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 3}
12-06 11:40:26.527  1234  1300 D CarPropertyService: getProperty: propId=0x4e82b19 areaId=0
12-06 11:40:26.150  2210  2231 I PyVehicleService: dashboard refresh ok, 4 props updated
12-06 11:40:26.176  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 26}
12-06 11:40:27.289  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:27.593  2210  2231 I PyVehicleService: dashboard refresh ok, 1 props updated
12-06 11:40:27.783  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 9}
12-06 11:40:27.436  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 59}
12-06 11:40:27.615  2345  2350 I art: Background concurrent copying GC freed 57371(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:27.205  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=27
12-06 11:40:28.757  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 46}
12-06 11:40:28.169  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=19
12-06 11:40:28.914  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 41}
12-06 11:40:28.613  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 72}
12-06 11:40:28.780  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 103}
12-06 11:40:28.760  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 95}
12-06 11:40:29.136  1234  1300 D CarPropertyService: getProperty: propId=0x33ebe6f areaId=0
12-06 11:40:29.900  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:29.783  2345  2350 I art: Background concurrent copying GC freed 49479(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:29.189  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 92}
12-06 11:40:29.480  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 38}
12-06 11:40:29.924  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 81}
12-06 11:40:30.279  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 15 lines
12-06 11:40:30.306  2210  2231 I PyVehicleService: dashboard refresh ok, 6 props updated
12-06 11:40:30.186  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 72}
12-06 11:40:30.509  2345  2350 I art: Background concurrent copying GC freed 52064(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:30.780  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 8 lines
12-06 11:40:30.630  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=3
12-06 11:40:31.454  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 32}
12-06 11:40:31.200  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=24
12-06 11:40:31.100  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 1 lines
12-06 11:40:31.349  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 115}
12-06 11:40:31.990  2345  2350 I art: Background concurrent copying GC freed 67560(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:31.828  2345  2350 I art: Background concurrent copying GC freed 14059(8MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:32.611  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 36 lines
12-06 11:40:32.395  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 3 lines
12-06 11:40:32.395  2210  2231 I PyVehicleService: dashboard refresh ok, 2 props updated
12-06 11:40:32.507  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=27
12-06 11:40:32.439  2345  2350 I art: Background concurrent copying GC freed 79192(1MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:32.291  2210  2231 I PyVehicleService: dashboard refresh ok, 4 props updated
12-06 11:40:33.374  2345  2350 I art: Background concurrent copying GC freed 79359(5MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:33.574  2345  2350 I art: Background concurrent copying GC freed 64339(5MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:33.733  2210  2231 I PyVehicleService: dashboard refresh ok, 6 props updated
12-06 11:40:33.014  1234  1300 D CarPropertyService: getProperty: propId=0x370310 areaId=0
12-06 11:40:33.043  1234  1300 D CarPropertyService: getProperty: propId=0x4afbc16 areaId=0
12-06 11:40:33.772  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 27 lines
12-06 11:40:34.919  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 4 lines
12-06 11:40:34.595  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 6}
12-06 11:40:34.075  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 426ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:34.439  1234  1300 D CarPropertyService: getProperty: propId=0x1ca25d5 areaId=0
12-06 11:40:34.996  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 17 lines
12-06 11:40:34.535  1234  1300 D CarPropertyService: getProperty: propId=0x5d0c79 areaId=0
12-06 11:40:35.982  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 18}
12-06 11:40:35.723  1234  1300 D CarPropertyService: getProperty: propId=0x4d43872 areaId=0
12-06 11:40:35.120  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 58}
12-06 11:40:35.540  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 45}
12-06 11:40:35.143  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 56}
12-06 11:40:35.615  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 30 lines
12-06 11:40:36.796  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 46}
12-06 11:40:36.975  1234  1300 D CarPropertyService: getProperty: propId=0x1188588 areaId=0
12-06 11:40:36.492  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 30}
12-06 11:40:36.519  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 100}
12-06 11:40:36.281  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 23 lines
12-06 11:40:36.285  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 81}
12-06 11:40:37.974  1234  1300 D CarPropertyService: getProperty: propId=0x184bdf5 areaId=0
12-06 11:40:37.699  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 112}
12-06 11:40:37.277  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 1}
12-06 11:40:37.038  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 79}
12-06 11:40:37.773  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 9}
12-06 11:40:37.240  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 70}
12-06 11:40:38.495  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 24 lines
12-06 11:40:38.351  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=10
12-06 11:40:38.890  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=26
12-06 11:40:38.828  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 57}
12-06 11:40:38.858  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:38.455  1234  1300 D CarPropertyService: getProperty: propId=0x1b48fab areaId=0
12-06 11:40:39.829  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=12
12-06 11:40:39.856  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 83}
12-06 11:40:39.297  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 433ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:39.669  2345  2350 I art: Background concurrent copying GC freed 25099(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:39.896  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=14
12-06 11:40:39.577  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 55}
12-06 11:40:40.843  2345  2350 I art: Background concurrent copying GC freed 61753(5MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:40.317  1234  1300 D CarPropertyService: getProperty: propId=0x9bcf76 areaId=0
12-06 11:40:40.311  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 88}
12-06 11:40:40.902  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=9
12-06 11:40:40.743  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 84}
12-06 11:40:40.726  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 41}
12-06 11:40:41.542  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=14
12-06 11:40:41.469  1234  1300 D CarPropertyService: getProperty: propId=0x2702864 areaId=0
12-06 11:40:41.747  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 119}
12-06 11:40:41.254  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:41.372  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 3}
12-06 11:40:41.396  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 38 lines
12-06 11:40:42.577  1234  1300 D CarPropertyService: getProperty: propId=0x5e920fc areaId=0
12-06 11:40:42.158  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=17
12-06 11:40:42.576  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:42.465  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 97}
12-06 11:40:42.288  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:42.528  1234  1300 D CarPropertyService: getProperty: propId=0x1c5198f areaId=0
12-06 11:40:43.302  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 72}
12-06 11:40:43.861  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 766ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:43.595  1234  1300 D CarPropertyService: getProperty: propId=0x83300a areaId=0
12-06 11:40:43.342  2345  2350 I art: Background concurrent copying GC freed 72493(2MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:43.321  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 115}
12-06 11:40:43.763  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 12}
12-06 11:40:44.251  1234  1300 D CarPropertyService: getProperty: propId=0x3605cc5 areaId=0
12-06 11:40:44.783  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 32 lines
12-06 11:40:44.783  2210  2231 I PyVehicleService: dashboard refresh ok, 3 props updated
12-06 11:40:44.826  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=10
12-06 11:40:44.139  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 788ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:44.632  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=22
12-06 11:40:45.775  2210  2231 I PyVehicleService: dashboard refresh ok, 4 props updated
12-06 11:40:45.682  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:45.387  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 103}
12-06 11:40:45.909  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:45.370  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=16
12-06 11:40:45.431  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 8 lines
12-06 11:40:46.251  2210  2231 I PyVehicleService: dashboard refresh ok, 2 props updated
12-06 11:40:46.384  1234  1300 D CarPropertyService: getProperty: propId=0x514db94 areaId=0
12-06 11:40:46.209  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 21 lines
12-06 11:40:46.993  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=8
12-06 11:40:46.482  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:46.663  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 38}
12-06 11:40:47.063  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 116}
12-06 11:40:47.598  1234  1300 D CarPropertyService: getProperty: propId=0x232a0b areaId=0
12-06 11:40:47.111  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=10
12-06 11:40:47.602  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 27}
12-06 11:40:47.520  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 76}
12-06 11:40:47.287  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 114}
12-06 11:40:48.561  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=20
12-06 11:40:48.490  2210  2231 I PyVehicleService: dashboard refresh ok, 5 props updated
12-06 11:40:48.496  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:48.936  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:48.560  2210  2231 I PyVehicleService: dashboard refresh ok, 6 props updated
12-06 11:40:48.494  1234  1300 D CarPropertyService: getProperty: propId=0xbd463d areaId=0
12-06 11:40:49.409  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:49.817  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 102}
12-06 11:40:49.059  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=25
12-06 11:40:49.913  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 16 lines
12-06 11:40:49.380  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 115}
12-06 11:40:49.431  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=22
12-06 11:40:50.160  2345  2350 I art: Background concurrent copying GC freed 21616(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:50.265  1234  1300 D CarPropertyService: getProperty: propId=0x1286ce8 areaId=0
12-06 11:40:50.528  2210  2231 I PyVehicleService: dashboard refresh ok, 7 props updated
12-06 11:40:50.547  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 66}
12-06 11:40:50.209  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 0}
12-06 11:40:50.866  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:51.360  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 10}
12-06 11:40:51.491  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 113}
12-06 11:40:51.978  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 6 lines
12-06 11:40:51.877  1234  1300 D CarPropertyService: getProperty: propId=0x458e6ca areaId=0
12-06 11:40:51.426  2345  2350 I art: Background concurrent copying GC freed 3494(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:51.846  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 100}
12-06 11:40:52.423  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=17
12-06 11:40:52.323  2345  2350 I art: Background concurrent copying GC freed 21650(5MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:52.313  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 71}
12-06 11:40:52.732  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 783ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:40:52.143  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 87}
12-06 11:40:52.472  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 86}
12-06 11:40:53.669  1234  1300 D CarPropertyService: getProperty: propId=0xf9a358 areaId=0
12-06 11:40:53.727  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=22
12-06 11:40:53.116  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=18
12-06 11:40:53.864  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=27
12-06 11:40:53.923  1234  1300 D CarPropertyService: getProperty: propId=0x1a7621c areaId=0
12-06 11:40:53.959  2345  2350 I art: Background concurrent copying GC freed 39062(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:54.773  2345  2350 I art: Background concurrent copying GC freed 40086(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:54.193  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=8
12-06 11:40:54.317  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 42}
12-06 11:40:54.481  2210  2231 I PyVehicleService: dashboard refresh ok, 5 props updated
12-06 11:40:54.457  1234  1300 D CarPropertyService: getProperty: propId=0x2a73c8d areaId=0
12-06 11:40:54.094  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:55.693  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 16}
12-06 11:40:55.184  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 12 lines
12-06 11:40:55.474  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 107}
12-06 11:40:55.232  2345  2350 I art: Background concurrent copying GC freed 12809(2MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:55.416  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 55}
12-06 11:40:55.942  1234  1300 D CarPropertyService: getProperty: propId=0x2bbb5ac areaId=0
12-06 11:40:56.949  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:56.785  2345  2350 I art: Background concurrent copying GC freed 85836(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:56.339  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 61}
12-06 11:40:56.015  2210  2231 I PyVehicleService: dashboard refresh ok, 5 props updated
12-06 11:40:56.716  1234  1300 D CarPropertyService: getProperty: propId=0x4e79e5e areaId=0
12-06 11:40:56.623  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 84}
12-06 11:40:57.193  2345  2350 I art: Background concurrent copying GC freed 35172(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:57.570  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 13}
12-06 11:40:57.300  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=25
12-06 11:40:57.626  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:40:57.784  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 17 lines
12-06 11:40:57.239  2345  2350 I art: Background concurrent copying GC freed 40123(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:58.730  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=18
12-06 11:40:58.967  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 72}
12-06 11:40:58.085  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 99}
12-06 11:40:58.427  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 73}
12-06 11:40:58.093  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 22 lines
12-06 11:40:58.272  2210  2231 I PyVehicleService: dashboard refresh ok, 3 props updated
12-06 11:40:59.996  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=14
12-06 11:40:59.925  1234  1300 D CarPropertyService: getProperty: propId=0x1e8b718 areaId=0
12-06 11:40:59.065  2345  2350 I art: Background concurrent copying GC freed 72584(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:59.931  2345  2350 I art: Background concurrent copying GC freed 35651(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:40:59.615  1234  1300 D CarPropertyService: getProperty: propId=0x2ad7913 areaId=0
12-06 11:40:59.701  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 36}
12-06 11:41:00.246  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:00.850  1234  1300 D CarPropertyService: getProperty: propId=0x2e7a0bc areaId=0
12-06 11:41:00.032  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 58}
12-06 11:41:00.774  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=9
12-06 11:41:00.629  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 25 lines
12-06 11:41:00.204  2345  2350 I art: Background concurrent copying GC freed 3142(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:01.540  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=4
12-06 11:41:01.344  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=5
12-06 11:41:01.581  2345  2350 I art: Background concurrent copying GC freed 35558(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:01.657  2210  2231 I PyVehicleService: dashboard refresh ok, 1 props updated
12-06 11:41:01.687  1234  1300 D CarPropertyService: getProperty: propId=0x5c5e56c areaId=0
12-06 11:41:01.982  1234  1300 D CarPropertyService: getProperty: propId=0x339b54c areaId=0
12-06 11:41:02.353  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=15
12-06 11:41:02.288  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=24
12-06 11:41:02.927  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=26
12-06 11:41:02.418  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:02.120  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:02.537  2345  2350 I art: Background concurrent copying GC freed 69939(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:03.328  2345  2350 I art: Background concurrent copying GC freed 56096(1MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:03.742  2210  2231 I PyVehicleService: dashboard refresh ok, 3 props updated
12-06 11:41:03.611  2345  2350 I art: Background concurrent copying GC freed 57783(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:03.607  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 112}
12-06 11:41:03.250  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:03.514  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 31}
12-06 11:41:04.995  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:04.931  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 67}
12-06 11:41:04.405  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 84}
12-06 11:41:04.933  2210  2231 I PyVehicleService: dashboard refresh ok, 1 props updated
12-06 11:41:04.377  1234  1300 D CarPropertyService: getProperty: propId=0x5535c3f areaId=0
12-06 11:41:04.431  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:05.665  2345  2350 I art: Background concurrent copying GC freed 22512(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:05.125  1234  1300 D CarPropertyService: getProperty: propId=0x488d031 areaId=0
12-06 11:41:05.532  2210  2231 I PyVehicleService: dashboard refresh ok, 1 props updated
12-06 11:41:05.903  1234  1300 D CarPropertyService: getProperty: propId=0xfd88bc areaId=0
12-06 11:41:05.303  2345  2350 I art: Background concurrent copying GC freed 60399(1MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:05.332  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 3}
12-06 11:41:06.460  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 114}
12-06 11:41:06.144  1234  1300 D CarPropertyService: getProperty: propId=0x32d93e4 areaId=0
12-06 11:41:06.313  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=1
12-06 11:41:06.332  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 39}
12-06 11:41:06.211  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=28
12-06 11:41:06.323  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 25}
12-06 11:41:07.362  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:07.016  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:07.647  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 68}
12-06 11:41:07.108  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 83}
12-06 11:41:07.280  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 115}
12-06 11:41:07.730  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:08.342  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:08.425  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 29 lines
12-06 11:41:08.314  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 110}
12-06 11:41:08.185  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 34}
12-06 11:41:08.680  1234  1300 D CarPropertyService: getProperty: propId=0x402ecbb areaId=0
12-06 11:41:08.823  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 47}
12-06 11:41:09.604  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 8 lines
12-06 11:41:09.683  2345  2350 I art: Background concurrent copying GC freed 40444(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:09.683  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 81}
12-06 11:41:09.939  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 56}
12-06 11:41:09.007  2345  2350 I art: Background concurrent copying GC freed 70574(1MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:09.256  2345  2350 I art: Background concurrent copying GC freed 38295(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:10.291  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=5
12-06 11:41:10.251  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 294ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:41:10.809  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 23}
12-06 11:41:10.919  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:10.768  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 117}
12-06 11:41:10.061  2345  2350 I art: Background concurrent copying GC freed 1348(8MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:11.674  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 41}
12-06 11:41:11.298  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=16
12-06 11:41:11.762  2345  2350 I art: Background concurrent copying GC freed 84196(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:11.608  2210  2231 I PyVehicleService: dashboard refresh ok, 2 props updated
12-06 11:41:11.114  1234  1300 D CarPropertyService: getProperty: propId=0x1524753 areaId=0
12-06 11:41:11.560  2345  2350 I art: Background concurrent copying GC freed 31847(8MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:12.810  1234  1300 D CarPropertyService: getProperty: propId=0x5ba98d4 areaId=0
12-06 11:41:12.500  1234  1300 D CarPropertyService: getProperty: propId=0x213d2e8 areaId=0
12-06 11:41:12.267  2345  2350 I art: Background concurrent copying GC freed 77033(8MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:12.459  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 73}
12-06 11:41:12.184  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:12.508  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 77}
12-06 11:41:13.452  1234  1300 D CarPropertyService: getProperty: propId=0x4079b0f areaId=0
12-06 11:41:13.074  1234  1300 D CarPropertyService: getProperty: propId=0x3f5945 areaId=0
12-06 11:41:13.655  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 72}
12-06 11:41:13.055  2345  2350 I art: Background concurrent copying GC freed 32191(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:13.321  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 89}
12-06 11:41:13.538  1234  1300 D CarPropertyService: getProperty: propId=0x5e860d5 areaId=0
12-06 11:41:14.510  1234  1300 D CarPropertyService: getProperty: propId=0x4b5a599 areaId=0
12-06 11:41:14.260  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 48}
12-06 11:41:14.674  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 88}
12-06 11:41:14.805  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:14.478  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=13
12-06 11:41:14.993  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=22
12-06 11:41:15.501  2210  2231 I PyVehicleService: dashboard refresh ok, 2 props updated
12-06 11:41:15.137  1234  1300 D CarPropertyService: getProperty: propId=0x4ce558e areaId=0
12-06 11:41:15.762  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 66}
12-06 11:41:15.246  1234  1300 W BpBinder: Slow Binder: BpBinder transact took 103ms, interface=android.hardware.automotive.vehicle.IVehicle
12-06 11:41:15.402  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=2
12-06 11:41:15.958  2345  2350 I art: Background concurrent copying GC freed 62851(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:16.734  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 87}
12-06 11:41:16.627  1234  1300 D CarPropertyService: getProperty: propId=0x5df5bf9 areaId=0
12-06 11:41:16.565  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 15}
12-06 11:41:16.428  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:16.316  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=11
12-06 11:41:16.164  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 5}
12-06 11:41:17.351  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=23
12-06 11:41:17.473  2345  2350 I art: Background concurrent copying GC freed 78418(3MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:17.957  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:17.390  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:17.428  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=6
12-06 11:41:17.562  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 101}
12-06 11:41:18.208  1234  1300 D CarPropertyService: getProperty: propId=0x3d76ce0 areaId=0
12-06 11:41:18.315  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=24
12-06 11:41:18.695  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=20
12-06 11:41:18.553  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 26}
12-06 11:41:18.707  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=1
12-06 11:41:18.019  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 79}
12-06 11:41:19.402  2345  2350 I art: Background concurrent copying GC freed 35384(9MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:19.275  2345  2350 I art: Background concurrent copying GC freed 86125(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:19.745  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 19}
12-06 11:41:19.140  2210  2231 I PyVehicleService: dashboard refresh ok, 3 props updated
12-06 11:41:19.859  1234  1300 D CarPropertyService: getProperty: propId=0x5c9a22a areaId=0
12-06 11:41:19.329  2210  2231 I PyVehicleService: dashboard refresh ok, 1 props updated
12-06 11:41:20.460  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:20.262  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 41}
12-06 11:41:20.685  1234  1300 D CarPropertyService: getProperty: propId=0x42786fd areaId=0
12-06 11:41:20.244  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 77}
12-06 11:41:20.526  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=4
12-06 11:41:20.319  2345  2350 I art: Background concurrent copying GC freed 5164(4MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:21.710  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=17
12-06 11:41:21.742  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 40}
12-06 11:41:21.901  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=4
12-06 11:41:21.729  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 68}
12-06 11:41:21.529  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=12
12-06 11:41:21.231  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:22.625  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 44}
12-06 11:41:22.025  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 108}
12-06 11:41:22.579  1234  1300 D CarPropertyService: getProperty: propId=0x3dcd177 areaId=0
12-06 11:41:22.686  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 84}
12-06 11:41:22.705  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 71}
12-06 11:41:22.793  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=30
12-06 11:41:23.240  900  1100 V InputDispatcher: Dropping event because the pointer is not down or we previously dropped the pointer down event.
12-06 11:41:23.092  1234  1300 D CarPropertyService: getProperty: propId=0x213a041 areaId=0
12-06 11:41:23.401  1234  1300 D CarPropertyService: getProperty: propId=0xf55ee9 areaId=0
12-06 11:41:23.953  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=12
12-06 11:41:23.286  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 90}
12-06 11:41:23.486  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 25}
12-06 11:41:24.681  1234  1300 D CarPropertyService: getProperty: propId=0x2ce4571 areaId=0
12-06 11:41:24.095  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 34 lines
12-06 11:41:24.823  1234  1300 D CarPropertyService: getProperty: propId=0x360e14e areaId=0
12-06 11:41:24.873  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 89}
12-06 11:41:24.123  2345  2350 I art: Background concurrent copying GC freed 4020(7MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:24.414  1234  1300 I CarAudioService: setGroupVolume zone=0 group=0 index=29
12-06 11:41:25.867  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 63}
12-06 11:41:25.907  2345  2350 I art: Background concurrent copying GC freed 62464(6MB) AllocSpace objects, 0(0B) LOS objects, 49% free
12-06 11:41:25.355  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': 4}
12-06 11:41:25.304  2210  2231 D PyVehicleService: event {'prop': 'FUEL', 'value': 72}
12-06 11:41:25.480  2210  2231 D PyVehicleService: event {'prop': 'GEAR', 'value': 82}
12-06 11:41:25.919  1234  1300 I CarAudioService: setGroupVolume zone=0 group=2 index=30
12-06 11:41:26.077  1234  1300 I CarAudioService: setGroupVolume zone=0 group=1 index=24
12-06 11:41:26.555  1234  1300 I chatty: uid=1000(system) Binder:1234_3 expire 40 lines
12-06 11:41:26.282  1234  1300 I CarAudioService: setGroupVolume zone=0 group=3 index=2
12-06 11:41:26.460  2210  2231 D PyVehicleService: event {'prop': 'HVAC_TEMP', 'value': 112}
12-06 11:41:26.391  2210  2231 D PyVehicleService: event {'prop': 'SPEED', 'value': None}
12-06 11:41:26.989  2210  2231 E PyVehicleService: Unhandled exception in event loop
12-06 11:41:26.931  2210  2231 E PyVehicleService: Traceback (most recent call last):
12-06 11:41:26.394  2210  2231 E PyVehicleService:   File "/vendor/app/dashboard/service.py", line 88, in _on_hal_event
12-06 11:41:26.039  2210  2231 E PyVehicleService:     self.tracker.handle(evt)
12-06 11:41:26.823  2210  2231 E PyVehicleService:   File "/vendor/app/dashboard/vehicle_state.py", line 57, in handle
12-06 11:41:26.139  2210  2231 E PyVehicleService:     handler(event["value"])
12-06 11:41:26.699  2210  2231 E PyVehicleService:   File "/vendor/app/dashboard/vehicle_state.py", line 78, in _apply_speed
12-06 11:41:26.519  2210  2231 E PyVehicleService:     self.state.speed_kmh = round(value * 3.6, 1)
12-06 11:41:26.279  2210  2231 E PyVehicleService: TypeError: unsupported operand type(s) for *: 'NoneType' and 'float'
12-06 11:41:26.316  900  960 I ActivityManager: Process com.example.dashboard (pid 2210) has died: fore TOP
12-06 11:41:27.369  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=63
12-06 11:41:27.021  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=60
12-06 11:41:27.619  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=19
12-06 11:41:27.276  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=24
12-06 11:41:27.264  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=29
12-06 11:41:27.225  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=87
12-06 11:41:28.533  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=30
12-06 11:41:28.948  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=0
12-06 11:41:28.403  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=69
12-06 11:41:28.245  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=0
12-06 11:41:28.505  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=70
12-06 11:41:28.665  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=108
12-06 11:41:29.561  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=97
12-06 11:41:29.639  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=10
12-06 11:41:29.574  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=105
12-06 11:41:29.851  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=113
12-06 11:41:29.992  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=88
12-06 11:41:29.341  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=101
12-06 11:41:30.354  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=33
12-06 11:41:30.907  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=13
12-06 11:41:30.320  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=2
12-06 11:41:30.733  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=103
12-06 11:41:30.712  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=26
12-06 11:41:30.703  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=50
12-06 11:41:31.987  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=20
12-06 11:41:31.844  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=24
12-06 11:41:31.163  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=20
12-06 11:41:31.636  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=42
12-06 11:41:31.502  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=88
12-06 11:41:31.577  1234  1300 D VehicleHal: onPropertyEvent prop=0x11600207 areaId=0 value=103
```

=== ASSISTANT ===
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


=== USER ===
QA báo thêm 2 bug: 1) gear value 4 phải hiển thị 'D' nhưng đang ra 'R'. 2) average_speed() sai: có 3 event SPEED (10, 20, 30 m/s → 36/72/108 km/h) xen kẽ với event GEAR và FUEL, kết quả đúng phải là 72.0 nhưng đang ra 43.2. Sửa giúp anh.

Current file `vehicle_state.py`:
```python
"""Vehicle state tracker used by the dashboard service.

Receives property events from the vehicle HAL bridge as dicts:
    {"prop": "SPEED", "value": 12.5}        # m/s
    {"prop": "GEAR", "value": 4}
and keeps an up-to-date VehicleState.
"""
import json
import time
from dataclasses import dataclass, asdict, field
from typing import Optional

GEAR_MAP = {1: "P", 2: "R", 3: "N", 4: "R", 5: "L"}
IGNITION_MAP = {0: "OFF", 1: "ACC", 2: "ON", 3: "START"}

FUEL_MIN = 0.0
FUEL_MAX = 100.0
HVAC_MIN = 16.0
HVAC_MAX = 30.0
HISTORY_LIMIT = 200


@dataclass
class VehicleState:
    speed_kmh: float = 0.0
    gear: str = "P"
    fuel_pct: float = 100.0
    doors_locked: bool = True
    hvac_temp: float = 22.0
    ignition: str = "OFF"
    odometer_km: float = 0.0


@dataclass
class EventRecord:
    prop: str
    value: object
    ts: float = field(default_factory=time.time)


class VehicleStateTracker:
    def __init__(self):
        self.state = VehicleState()
        self.history = []
        self._speed_samples = []
        self._event_count = 0
        self._handlers = {
            "SPEED": self._apply_speed,
            "GEAR": self._apply_gear,
            "FUEL": self._apply_fuel,
            "DOOR_LOCK": self._apply_door_lock,
            "HVAC_TEMP": self._apply_hvac,
            "IGNITION": self._apply_ignition,
            "ODOMETER": self._apply_odometer,
        }

    # ------------------------------------------------------------------ events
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

    def handle_many(self, events) -> int:
        applied = 0
        for e in events:
            if self.handle(e):
                applied += 1
        return applied

    def _record(self, prop, value):
        self.history.append(EventRecord(prop, value))
        if len(self.history) > HISTORY_LIMIT:
            self.history.pop(0)

    # ---------------------------------------------------------------- handlers
    def _apply_speed(self, value):
        self.state.speed_kmh = round(value * 3.6, 1)
        self._speed_samples.append(self.state.speed_kmh)

    def _apply_gear(self, value):
        self.state.gear = GEAR_MAP.get(value, "?")

    def _apply_fuel(self, value):
        self.state.fuel_pct = max(FUEL_MIN, min(FUEL_MAX, float(value)))

    def _apply_door_lock(self, value):
        self.state.doors_locked = bool(value)

    def _apply_hvac(self, value):
        self.state.hvac_temp = max(HVAC_MIN, min(HVAC_MAX, float(value)))

    def _apply_ignition(self, value):
        self.state.ignition = IGNITION_MAP.get(value, "UNKNOWN")

    def _apply_odometer(self, value):
        v = float(value)
        if v >= self.state.odometer_km:
            self.state.odometer_km = v

    # ----------------------------------------------------------------- queries
    def average_speed(self) -> float:
        """Average of all received speed samples, in km/h."""
        if not self._speed_samples:
            return 0.0
        return round(sum(self._speed_samples) / self._event_count, 1)

    def max_speed(self) -> float:
        return max(self._speed_samples) if self._speed_samples else 0.0

    def is_moving(self) -> bool:
        return self.state.speed_kmh > 0.5

    def needs_refuel(self, threshold: float = 10.0) -> bool:
        return self.state.fuel_pct < threshold

    def is_parked(self) -> bool:
        return self.state.gear == "P" and not self.is_moving()

    def can_unlock_doors(self) -> bool:
        return self.is_parked() or self.state.ignition == "OFF"

    def describe(self) -> str:
        s = self.state
        return (
            f"{s.speed_kmh:.1f} km/h, gear {s.gear}, fuel {s.fuel_pct:.0f}%, "
            f"doors {'locked' if s.doors_locked else 'unlocked'}, "
            f"hvac {s.hvac_temp:.1f}C, ignition {s.ignition}"
        )

    def last_n_events(self, n: int):
        if n <= 0:
            return []
        return self.history[-n:]

    def events_for(self, prop: str):
        return [r for r in self.history if r.prop == prop]

    def event_count(self) -> int:
        return self._event_count

    # ------------------------------------------------------------ persistence
    def snapshot(self) -> dict:
        return asdict(self.state)

    def to_json(self) -> str:
        return json.dumps(self.snapshot(), sort_keys=True)

    @classmethod
    def from_json(cls, text: str) -> "VehicleStateTracker":
        t = cls()
        data = json.loads(text)
        for k, v in data.items():
            if hasattr(t.state, k):
                setattr(t.state, k, v)
        return t

    def reset(self):
        self.state = VehicleState()
        self.history.clear()
        self._speed_samples.clear()
        self._event_count = 0


def replay(events, tracker: Optional[VehicleStateTracker] = None) -> VehicleStateTracker:
    """Replay a list of recorded events into a (new) tracker."""
    t = tracker or VehicleStateTracker()
    t.handle_many(events)
    return t


def load_events(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

```