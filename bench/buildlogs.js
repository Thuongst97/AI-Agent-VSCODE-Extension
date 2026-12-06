// Synthetic build/test logs (Gradle Kotlin compile, Gradle unit test, AOSP Soong/Ninja)
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
exports.gradleCompile = () => {
  const o = ['Starting a Gradle Daemon (subsequent builds will be faster)', '> Configure project :app'];
  for (let i = 0; i < 40; i++) o.push(`Download https://maven.google.com/androidx/lib${i}/1.${i}.0/lib${i}-1.${i}.0.pom`);
  const tasks = ['preBuild', 'preDebugBuild', 'mergeDebugResources', 'processDebugManifest', 'generateDebugBuildConfig', 'checkDebugAarMetadata', 'mapDebugSourceSetPaths', 'createDebugCompatibleScreenManifests', 'extractDeepLinksDebug', 'processDebugMainManifest', 'mergeDebugShaders', 'compileDebugAidl', 'compileDebugRenderscript', 'dataBindingGenBaseClassesDebug'];
  for (const m of [':core', ':vehicle', ':app']) for (const t of tasks) o.push(`> Task ${m}:${t} ${['UP-TO-DATE', 'NO-SOURCE', 'FROM-CACHE', ''][Math.floor(rnd() * 4)]}`.trimEnd());
  o.push('> Task :vehicle:compileDebugKotlin FAILED');
  o.push("e: file:///home/u/proj/vehicle/src/main/java/com/example/vehicle/VehicleRepo.kt:42:17 Unresolved reference: getPropertyValue");
  o.push("e: file:///home/u/proj/vehicle/src/main/java/com/example/vehicle/VehicleRepo.kt:58:9 Type mismatch: inferred type is Float? but Float was expected");
  for (let i = 0; i < 12; i++) o.push(`w: file:///home/u/proj/vehicle/src/main/java/com/example/vehicle/Util${i}.kt:${10 + i}:5 Parameter 'ctx' is never used`);
  o.push('', 'FAILURE: Build failed with an exception.', '', '* What went wrong:', "Execution failed for task ':vehicle:compileDebugKotlin'.", '> A failure occurred while executing org.jetbrains.kotlin.compilerRunner.GradleCompilerRunnerWithWorkers$GradleKotlinCompilerWorkAction', '   > Compilation error. See log for more details', '', '* Try:', '> Run with --stacktrace option to get the stack trace.', '> Run with --info or --debug option to get more log output.', '', 'BUILD FAILED in 1m 12s', '58 actionable tasks: 9 executed, 49 up-to-date');
  return o;
};
exports.gradleTest = () => {
  const o = ['> Task :vehicle:compileDebugUnitTestKotlin', '> Task :vehicle:testDebugUnitTest'];
  for (let i = 0; i < 60; i++) o.push(`VehicleRepoTest > test_case_${i}() PASSED`);
  o.push('', 'VehicleRepoTest > onPropertyEvent_gearPark_mapsToP() FAILED', '    java.lang.AssertionError: expected:<P> but was:<R>');
  const fw = ['org.junit.Assert.fail(Assert.java:89)', 'org.junit.Assert.failNotEquals(Assert.java:835)', 'org.junit.Assert.assertEquals(Assert.java:120)', 'com.example.vehicle.VehicleRepoTest.onPropertyEvent_gearPark_mapsToP(VehicleRepoTest.kt:77)', 'java.base/jdk.internal.reflect.NativeMethodAccessorImpl.invoke0(Native Method)', 'java.base/java.lang.reflect.Method.invoke(Method.java:568)', 'org.junit.runners.model.FrameworkMethod$1.runReflectiveCall(FrameworkMethod.java:59)', 'org.junit.internal.runners.model.ReflectiveCallable.run(ReflectiveCallable.java:12)', 'org.junit.runners.ParentRunner.run(ParentRunner.java:413)', 'org.gradle.api.internal.tasks.testing.junit.JUnitTestClassExecutor.runTestClass(JUnitTestClassExecutor.java:112)', 'worker.org.gradle.process.internal.worker.GradleWorkerMain.main(GradleWorkerMain.java:74)'];
  for (let i = 0; i < 40; i++) o.push(`        at ${fw[i % fw.length]}`);
  o.push('', '61 tests completed, 1 failed', '', '> Task :vehicle:testDebugUnitTest FAILED', '', 'FAILURE: Build failed with an exception.', '', '* What went wrong:', "Execution failed for task ':vehicle:testDebugUnitTest'.", '> There were failing tests. See the report at: file:///home/u/proj/vehicle/build/reports/tests/testDebugUnitTest/index.html', '', 'BUILD FAILED in 34s');
  return o;
};
exports.soong = () => {
  const o = ['============================================', 'PLATFORM_VERSION_CODENAME=REL', 'PLATFORM_VERSION=14', 'TARGET_PRODUCT=aosp_car_x86_64', '============================================'];
  for (let i = 0; i < 500; i++) o.push(`[ ${Math.floor(i / 5)}% ${i}/2000] ${['//packages/services/Car/service:CarService javac', '//hardware/interfaces/automotive/vehicle/aidl:android.hardware.automotive.vehicle-V2-ndk clang++ src.cpp', '//frameworks/base:framework-minus-apex metalava', '//system/core/libutils:libutils clang++ Threads.cpp'][i % 4]}`);
  o.push('FAILED: out/soong/.intermediates/hardware/interfaces/automotive/vehicle/aidl/impl/vhal/obj/src/DefaultVehicleHal.o');
  o.push('PWD=/proc/self/cwd prebuilts/clang/host/linux-x86/clang-r487747c/bin/clang++ -c -Wall -Werror ' + '-I x '.repeat(40) + ' hardware/interfaces/automotive/vehicle/aidl/impl/vhal/src/DefaultVehicleHal.cpp');
  o.push("hardware/interfaces/automotive/vehicle/aidl/impl/vhal/src/DefaultVehicleHal.cpp:412:23: error: no member named 'getPropConfig' in 'android::hardware::automotive::vehicle::IVehicleHardware'");
  o.push('    auto config = mVehicleHardware->getPropConfig(propId);', '                  ~~~~~~~~~~~~~~~~  ^');
  o.push("hardware/interfaces/automotive/vehicle/aidl/impl/vhal/src/DefaultVehicleHal.cpp:418:5: error: use of undeclared identifier 'config'", '    config.access = VehiclePropertyAccess::READ;', '    ^');
  o.push('2 errors generated.');
  for (let i = 0; i < 30; i++) o.push(`[ 26% ${500 + i}/2000] //frameworks/base:services javac`);
  o.push('17:43:12 ninja failed with: exit status 1', 'ninja: build stopped: subcommand failed.', '', '#### failed to build some targets (12:31 (mm:ss)) ####');
  return o;
};
