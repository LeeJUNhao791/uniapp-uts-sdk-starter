# uniapp-uts-sdk-starter

[简体中文](README.md) · [Source releases](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases)

[![Android AAR build on main](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml/badge.svg?branch=main)](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml)
[![Release](https://img.shields.io/github/v/release/LeeJUNhao791/uniapp-uts-sdk-starter?include_prereleases)](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A source-buildable Android AAR, a uni-app UTS plugin, and a Vue 3 demo page. Tap **Simulate scan** (「模拟扫码」) or **Simulate delayed scan** (「延时模拟扫码」) to receive a native AAR callback displaying `DEMO-0001`. The sample requires no PDA hardware, vendor SDK, or backend service.

Targeted at **uni-app Vue 3 Android apps** with `minSdk` configured to 23. The example emits a simulated barcode so you can verify how your own AAR integrates into uni-app.

[Android quickstart (Chinese)](docs/android-quickstart.md) · [Android AAR build checks](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml) · [v0.3 delivery notes](docs/callback-delivery.md)

### v0.3.0-preview.1 Async Main-Thread Callback & Offline Verification

![uniapp-uts-sdk-starter v0.3.0-preview.1 15-second offline verification demo showing mock main-thread dispatch checks, Java SDK worker tests, empty public AppID check, and 2026-12-12 scoped compile boundaries](docs/images/uts-v03-demo.gif)

![uniapp-uts-sdk-starter v0.3.0-preview.1 async main-thread callback and 3-layer stale-subscription guard architecture](docs/images/uts-v03-flow.svg)

> **Offline verification scope & honest provenance (`v0.3.0-preview.1`)**: The current source candidate targets **uni-app Vue 3 Android / the observed HBuilderX 5.07 toolchain**, adding [main-thread dispatch and a queued-delivery check](docs/callback-delivery.md) while keeping the default Java demo SDK unchanged. The 15-second GIF above is rendered from real local offline check outputs ([sanitized transcript](docs/images/uts-v03-transcript.txt) · [renderer script](scripts/render_v03_demo.py) · [2026-12-12 compile record](docs/callback-compile-20261212.json)) covering the deterministic Node mock dispatcher, real Java thread tests, empty public AppID check, and scoped UTS-to-Kotlin / Kotlin type compilation for two modules. It does **not** cover full HBuilderX project packaging, APK installation, live JS↔UTS runtime bridge behavior, or physical-device acceptance (the historical `v0.1.1` Pixel 4 XL record below does not validate this preview).

## 1. Build and verify the sample AAR

Install JDK 17 and Android SDK Platform 35, and point `JAVA_HOME` and `ANDROID_HOME` to their installation directories. Run from the repository root.

Windows PowerShell

```powershell
cd android-sdk
.\gradlew.bat verifyDemoScanner stageDemoAar
```

macOS / Linux

```sh
cd android-sdk
./gradlew verifyDemoScanner stageDemoAar
```

After printing `PASS DemoScanner lifecycle and callbacks`, `stageDemoAar` copies `demo-scanner-release.aar` into `demo/uni_modules/ljh-sdk-starter/utssdk/app-android/libs/`. Re-running the same command updates that file. The AAR is built from the Java sources in this repository.

Run the deterministic `v0.3.0-preview.1` main-thread callback delivery regression check offline with Node (no npm packages required):

```sh
node tests/callback_delivery.cjs demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts onScan stopScan stopScan onScan demo/pages/index/index.vue
```

## 2. Verify in an Android app

Use HBuilderX (tested with 5.07), a DCloud account, and an Android phone with USB debugging enabled. Follow the [Android quickstart (Chinese)](docs/android-quickstart.md) to obtain a test AppID, create a custom Android debug base, and run it on your device:

1. Import `demo` in HBuilderX and sign in. In `manifest.json` → **Basic Configuration** (「基础配置」), obtain your own test AppID (「获取」 or 「重新获取」) and keep it in your local test copy. [DCloud AppID guide](https://uniapp.dcloud.net.cn/dev/app/introduction.html)
2. Open **Publish** (「发行」) → **Native App Cloud Packaging** (「原生 App 云打包」). Choose Android, enter a test package name, select the public test certificate, and enable **Create custom debug base** (「制作自定义调试基座」). The resulting APK is `demo/unpackage/debug/android_debug.apk`. [DCloud Android packaging guide](https://uniapp.dcloud.net.cn/tutorial/run/run-app.html)
3. Connect the phone over USB, allow debugging, and run `demo` with **Custom base** (「自定义基座」) → **Local base** (「本地基座」). Rebuild the custom base whenever the AAR or native configuration changes.

Once running, verify immediate callbacks against the table below (the callback count is kept within the current page session):

| Action | Expected result |
| --- | --- |
| Tap **Simulate scan** (「模拟扫码」) right after opening | Count stays at `0`. |
| Tap **Start listening** (「开始监听」), then tap **Simulate scan** twice | Count reaches `2`, latest barcode is `DEMO-0001`. |
| Tap **Stop listening** (「停止监听」), then tap **Simulate scan** | Count stays at `2`. |
| Start listening again and tap **Simulate scan** once | Count reaches `3`. |
| Background the app, return to it, and tap **Simulate scan** directly | Count stays at `3`; listening must be started again. |

After reopening the demo page, verify asynchronous delayed callbacks separately:

| Action | Expected result |
| --- | --- |
| Start listening, tap **Simulate delayed scan** (「延时模拟扫码」), and wait | Shows waiting for native SDK callback, then count increments to `1` after about 2 seconds. |
| Tap **Simulate delayed scan** again, then tap **Stop listening** or background the app before the result arrives | After waiting more than 2 seconds, count stays at `1`. |
| Start listening, tap **Simulate delayed scan**, then immediately stop and restart listening | When the earlier request matures, count stays at `1`. Tap **Simulate delayed scan** again; once the new result arrives, count increments to `2`. |

## 3. Replace with your own AAR or JAR

Follow the [text-validation AAR replacement guide](docs/replace-aar.md). In a clean copy, build `stageDemoAar :text-check:verifyTextCheck :text-check:assembleRelease` (expecting `PASS TextChecker success, empty input and UTF-16 length`, producing `android-sdk/text-check/build/outputs/aar/text-check-release.aar`), replace the AAR and the three files under [`examples/text-check/demo`](examples/text-check/demo), rebuild the custom debug base, and verify on Android that `hello` returns length `5` (`长度 5`) and empty input returns `EMPTY_INPUT` (`错误 EMPTY_INPUT`). Both text-check results were checked on a Pixel 4 XL for the **v0.2.1** source release ([device verification in the v0.2.1 release notes](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.2.1)).

- [API types](demo/uni_modules/ljh-sdk-starter/utssdk/interface.uts) define the methods and callback types exposed to uni-app pages.
- [Android UTS bridge](demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts) imports Java classes and implements the SDK callback interface.
- [Demo page](demo/pages/index/index.vue) calls the plugin and stops listening on page hide and unload.

Place your AAR/JAR in the plugin's `utssdk/app-android/libs/` directory. If your SDK publishes Maven coordinates, prefer declaring Maven dependencies in `dependencies` inside `app-android/config.json`. Add required permissions, resources, ProGuard/R8 rules, and dependencies per your SDK documentation, then update the class names, types, and lifecycle methods in the UTS bridge. [DCloud Android native configuration](https://uniapp.dcloud.net.cn/plugin/uts-plugin.html#android%E5%B9%B3%E5%8F%B0%E5%8E%9F%E7%94%9F%E9%85%8D%E7%BD%AE)

### Using with the sister tool `aar2uts`

This starter repository provides the runnable Gradle + HBuilderX + Vue 3 reference project for building an AAR from source and verifying callback lifecycles on a device. When you already have a prebuilt third-party `.aar` or `.jar`, the sister tool [aar2uts](https://github.com/LeeJUNhao791/aar2uts) (pure Python 3.11+ standard library; no JDK or Gradle required for core static inspection or scaffold generation) complements it:

- **`aar2uts inspect <sdk.aar>`**: Statically inspects `AndroidManifest.xml` (package, `minSdkVersion`, permissions, `<service>`/`<receiver>`), JVM `.class` public APIs and callback interfaces, and 16 KB ELF `PT_LOAD` page alignment for 64-bit `.so` libraries, outputting structured JSON diagnostics.
- **`aar2uts generate <sdk.aar> --out <new-plugin-dir> --plugin-id <plugin-id>`**: Scaffolds a fresh `utssdk` Android plugin (`interface.uts`, `app-android/config.json`, `app-android/index.uts`, and copied `libs/`) using this starter's `@UTSJS.keepAlive` and `activeSubscriptionId` stale-subscription guard pattern (refusing to overwrite an existing `--out` path). Refine inferred types and native config manually, then package an HBuilderX custom debug base and verify on a physical device using this starter's workflow.

Legacy plugins obtained modules via `uni.requireNativePlugin()` and typically delivered results over global events. After migrating to UTS, import functions directly from `uni_modules` and receive native results via typed callbacks. Persistent callbacks require `@UTSJS.keepAlive`; callers should register once per page session and call `stopScan()` on exit to release the native SDK listener. [DCloud keepAlive guide](https://uniapp.dcloud.net.cn/plugin/uts-plugin.html#keepalive)

`simulateDelayedScan()` returns `true` when the request is queued. Results are produced on a Java worker thread and delivered through the same callback. Java checks the subscription ID to see whether the request is still active, and the page also checks the current subscription ID to ignore stale results that already entered the UTS bridge before arriving at the page.

In **v0.3.0-preview.1**, the preview bridge re-checks the subscription ID and receiver inside the closure dispatched on the UTS main thread, and `stopScan()` invalidates old queued tasks before stopping the native listener. Callbacks are now delivered asynchronously; see [callback delivery notes and verification boundaries](docs/callback-delivery.md) for stop, page hide/unload, and re-subscription behavior.

If the project compiles but the phone receives no callbacks, check in order: USB debugging, which custom base was actually launched, the base build timestamp, whether the AAR is the latest build, whether the Java callback fired, and whether the page already stopped listening.

## Verification record

- **GitHub Actions**: Builds both sample AARs from a clean checkout, runs Java tests, runs `tests/callback_delivery.cjs`, verifies the staged scanner AAR copy, and checks that the public AppID is empty.
- **Local offline checks (`v0.3.0-preview.1`)**: JDK 17 compilation and execution of `DemoScannerTest` and `TextCheckerTest` passed, Node 22 ran `tests/callback_delivery.cjs` cleanly, and public `manifest.json` AppID is empty (see [sanitized transcript](docs/images/uts-v03-transcript.txt) and [renderer script](scripts/render_v03_demo.py)).
- **HBuilderX 5.07 scoped compile (2026-12-12)**: Independently copied starter module and `aar2uts`-generated source fixture plugin both passed real UTS-to-Kotlin transpilation and K2JVMCompiler type compilation (all four stages exit 0; see [compile record](docs/callback-compile-20261212.json); excludes full project packaging and device execution).
- **2026-11-16, Pixel 4 XL / Android 11 (API 30)** *(historical `v0.1.1` baseline; does not validate `v0.3.0-preview.1`)*: Tested with an HBuilderX 5.07 custom debug base. Count stayed `0` before listening, received `DEMO-0001` twice after starting, stayed `2` after stopping, incremented to `3` after restarting, and stayed `3` after backgrounding and returning. Confirmed the APK installed on the phone matched the local custom base SHA-256.

### Historical physical-device evidence (`v0.1.1` baseline)

<img src="docs/images/pixel-4-xl-callback.png" width="260" alt="Historical v0.1.1 sample app on a Pixel 4 XL showing the DEMO-0001 immediate callback result">

The screenshot above is preserved as **historical `v0.1.1` immediate-callback physical-device evidence captured on a Pixel 4 XL on 2026-11-16** (not a `v0.3.0-preview.1` device test); **v0.2.x** added **Simulate delayed scan** and the standalone [AAR replacement guide](docs/replace-aar.md), while `v0.3.0-preview.1` physical-device bridge acceptance must be recorded separately with a newly built custom debug base bound to the candidate SHA.

## License

Read the [contribution guide](CONTRIBUTING.md) before reporting an issue or sending a change.

The example source is [MIT licensed](LICENSE). The Gradle Wrapper uses Apache-2.0 as noted in its files. Follow your SDK's distribution terms when integrating third-party dependencies.
