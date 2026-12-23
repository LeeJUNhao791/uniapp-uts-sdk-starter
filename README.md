# uniapp-uts-sdk-starter

[English quickstart](README.en.md) · [发布版本](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases)

[![main 分支 Android AAR 构建](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml/badge.svg?branch=main)](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml)
[![发布版本](https://img.shields.io/github/v/release/LeeJUNhao791/uniapp-uts-sdk-starter?include_prereleases)](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases)
[![MIT 许可证](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

一个可从源码构建的 Android AAR、一个 uni-app UTS 插件和一个 Vue 3 示例页。点「模拟扫码」或「延时模拟扫码」，页面收到原生 AAR 回调并显示 `DEMO-0001`。示例无需 PDA、厂商 SDK 或网络服务。

面向 **uni-app Vue 3 的 Android App**，最低 Android SDK 配置为 23。示例只生成模拟条码，适合用来验证自己的 AAR 如何接进 uni-app。

[Android 图文上手指南](docs/android-quickstart.md) · [示例 AAR 构建检查](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml) · [v0.3 派发说明](docs/callback-delivery.md)

### v0.3.0-preview.1 异步主线程回调与离线验证演示

![uniapp-uts-sdk-starter v0.3.0-preview.1 15 秒离线验证演示，包含模拟主线程派发检查、Java SDK 线程测试、公共 AppID 检查及 2026-12-12 限定编译边界](docs/images/uts-v03-demo.gif)

![uniapp-uts-sdk-starter v0.3.0-preview.1 异步主线程回调与三层过期订阅防护架构图](docs/images/uts-v03-flow.svg)

> **离线验证范围与透明声明（`v0.3.0-preview.1`）**：当前源码候选面向 **uni-app Vue 3 Android / 观察到的 HBuilderX 5.07 工具链**，新增[主线程派发与排队交付时检查](docs/callback-delivery.md)，默认 Java 模拟 SDK 保留。上方 15 秒 GIF 由本地离线校验脚本真实输出渲染（[完整脱敏日志](docs/images/uts-v03-transcript.txt) · [渲染脚本](scripts/render_v03_demo.py) · [2026-12-12 编译记录](docs/callback-compile-20261212.json)），仅覆盖 Node 确定性模拟调度、真实 Java 线程测试、空公共 AppID 检查及两个限定模块的 UTS→Kotlin/类型编译；**不含**完整 HBuilderX 工程打包、APK 安装、真机 JS↔UTS 运行时桥接或实机验收（下方历史 `v0.1.1` Pixel 4 XL 真机记录不覆盖此预览版本）。

## 1. 构建和验证示例 AAR

安装 JDK 17、包含 Android SDK Platform 35 的 Android SDK，并让 `JAVA_HOME` 和 `ANDROID_HOME` 指向对应目录。从仓库根目录执行。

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

看到 `PASS DemoScanner lifecycle and callbacks` 后，`stageDemoAar` 会把 `demo-scanner-release.aar` 复制到 `demo/uni_modules/ljh-sdk-starter/utssdk/app-android/libs/`。再次执行同一命令会更新该文件。AAR 由仓库里的 Java 源码生成。

可使用本地 Node（无需安装 npm 包）离线运行 `v0.3.0-preview.1` 的确定性主线程派发与过期回调回归检查：

```sh
node tests/callback_delivery.cjs demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts onScan stopScan stopScan onScan demo/pages/index/index.vue
```

## 2. 在 Android App 中验收

使用 HBuilderX（实测 5.07）、DCloud 账号和开启 USB 调试的 Android 手机。按[图文上手指南](docs/android-quickstart.md)获取测试 AppID、制作 Android 自定义调试基座并运行到手机：

1. 在 HBuilderX 导入 `demo` 并登录。打开 `manifest.json` →「基础配置」，获取或重新获取你自己的测试 AppID，并仅保存在本地测试副本中。[DCloud AppID 说明](https://uniapp.dcloud.net.cn/dev/app/introduction.html)
2. 打开「发行」→「原生 App 云打包」。选择 Android、填写测试包名、选用公共测试证书，并勾选「制作自定义调试基座」，生成 `demo/unpackage/debug/android_debug.apk`。[DCloud Android 打包指南](https://uniapp.dcloud.net.cn/tutorial/run/run-app.html)
3. 通过 USB 连接手机并允许调试，使用「自定义基座」→「本地基座」运行 `demo`。每次更新 AAR 或原生配置后都需要重新制作自定义基座。

基座运行后按下表验收即时回调（回调计数在当前页面会话内保留）：

| 操作 | 预期结果 |
| --- | --- |
| 初次打开后直接点「模拟扫码」 | 计数保持 `0`。 |
| 点「开始监听」，再点两次「模拟扫码」 | 计数达到 `2`，最近条码为 `DEMO-0001`。 |
| 点「停止监听」，再点「模拟扫码」 | 计数保持 `2`。 |
| 重新开始监听，模拟扫码一次 | 计数达到 `3`。 |
| 把 App 切到后台再回来，直接模拟扫码 | 计数保持 `3`，页面需要重新开始监听。 |

重新打开示例页后，可以单独验证异步延时回调：

| 操作 | 预期结果 |
| --- | --- |
| 开始监听，点「延时模拟扫码」并等待 | 先显示「等待原生 SDK 回调」，约 2 秒后计数增至 `1`。 |
| 再点「延时模拟扫码」，在结果返回前点「停止监听」或切到后台 | 等待超过 2 秒后，计数保持 `1`。 |
| 开始监听，点「延时模拟扫码」，立即停止并重新开始监听 | 上一次请求到期后，计数保持 `1`。再次点「延时模拟扫码」，收到结果后计数增至 `2`。 |

## 3. 换成你的 AAR 或 JAR

[跟做文本校验 AAR 替换示例](docs/replace-aar.md)。在干净副本中执行 `stageDemoAar :text-check:verifyTextCheck :text-check:assembleRelease`（预期输出 `PASS TextChecker success, empty input and UTF-16 length` 并生成 `android-sdk/text-check/build/outputs/aar/text-check-release.aar`），替换 AAR 及 [`examples/text-check/demo`](examples/text-check/demo) 下的三个文件，重新制作自定义调试基座，最后在 Android 上确认 `hello` 返回长度 `5`（`长度 5`），空输入返回 `EMPTY_INPUT`（`错误 EMPTY_INPUT`）。两项文本校验结果已在 **v0.2.1** 源码发布时于 Pixel 4 XL 上实测确认（[v0.2.1 发布说明中的真机验证记录](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.2.1)）。

- [API 类型](demo/uni_modules/ljh-sdk-starter/utssdk/interface.uts) 定义 uni-app 页面能看到的方法和回调类型。
- [Android UTS 桥](demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts) 导入 Java 类，实现 SDK 的回调接口。
- [演示页](demo/pages/index/index.vue) 调用插件，并在页面隐藏和卸载时停止监听。

把你的 AAR/JAR 放到插件的 `utssdk/app-android/libs/`。如果 SDK 有 Maven 坐标，优先在 `app-android/config.json` 的 `dependencies` 中使用 Maven 依赖。按 SDK 文档补所需的权限、资源、混淆规则和依赖，再替换 UTS 桥里的类名、类型和生命周期方法。[DCloud Android 原生配置](https://uniapp.dcloud.net.cn/plugin/uts-plugin.html#android%E5%B9%B3%E5%8F%B0%E5%8E%9F%E7%94%9F%E9%85%8D%E7%BD%AE)

### 配合姊妹工具 `aar2uts`

本仓库提供可运行 Gradle + HBuilderX + Vue 3 的最小起手项目与真机回调参考；如果你已有现成的第三方 `.aar` / `.jar`，可配合姊妹工具 [aar2uts](https://github.com/LeeJUNhao791/aar2uts)（纯 Python 3.11+ 标准库实现，静态检查与脚手架生成阶段无需 JDK 或 Gradle）辅助接入：

- **`aar2uts inspect <sdk.aar>`**：静态检查 `AndroidManifest.xml`（包名、`minSdkVersion`、权限、`<service>`/`<receiver>`）、JVM `.class` 公开方法与回调接口，以及 64 位 `.so` 的 16 KB ELF `PT_LOAD` 页对齐状态，并输出结构化 JSON 诊断。
- **`aar2uts generate <sdk.aar> --out <新插件目录> --plugin-id <插件ID>`**：按本仓库同一套 `@UTSJS.keepAlive` 与 `activeSubscriptionId` 过期订阅防护模式生成全新的 `utssdk` 初始插件脚手架（拒绝覆盖已存在的 `--out` 目录）。生成后仍需人工细化类型与原生配置，并按本仓库流程在 HBuilderX 中打 Android 自定义调试基座完成真机验证。

旧式插件通过 `uni.requireNativePlugin()` 获取模块，通常通过全局事件收结果。迁移后从 `uni_modules` 直接导入函数，原生结果经类型化回调送给页面。持续回调使用 `@UTSJS.keepAlive`。调用方应在一个页面会话里注册一次，并在离开时调用 `stopScan()`，释放原生 SDK 的监听器。[DCloud 持续回调指南](https://uniapp.dcloud.net.cn/plugin/uts-plugin.html#keepalive)

`simulateDelayedScan()` 返回 `true` 表示请求已排队。结果由 Java 工作线程产生，并通过原有回调送回页面。Java 用订阅编号判断请求是否仍有效。页面也检查当前的订阅编号，以忽略已经进入 UTS 桥、但到达页面时已过期的结果。

在 **v0.3.0-preview.1** 中，预览桥在 UTS 主线程派发的闭包内再核对订阅编号与接收方；`stopScan()` 在停止原生监听之前先失效旧队列任务。回调现在异步交付，停止、页面隐藏/卸载与重订阅场景详见[派发说明及验证边界](docs/callback-delivery.md)。

如果能编译但手机收不到回调，依次核对 USB 调试、实际启动的基座、基座打包时间、AAR 是否是最新构建、Java 回调是否触发，以及页面是否已停止监听。

## 验证记录

- **GitHub Actions**：从干净检出构建两个示例 AAR、运行 Java 测试、运行 `tests/callback_delivery.cjs` 确定性回调回归、核对扫码 AAR 副本并检查公开 AppID 为空。
- **本地离线检查（`v0.3.0-preview.1`）**：JDK 17 编译并运行 `DemoScannerTest` 与 `TextCheckerTest` 通过，Node 22 运行 `tests/callback_delivery.cjs` 通过，公开 `manifest.json` AppID 为空（见[脱敏日志](docs/images/uts-v03-transcript.txt)与[渲染脚本](scripts/render_v03_demo.py)）。
- **HBuilderX 5.07 限定编译（2026-12-12）**：独立复制的 starter 模块与 `aar2uts` 生成的源码 fixture 插件均通过真实 UTS→Kotlin 与 K2JVMCompiler 类型编译（四阶段均退出 0，详见[编译记录](docs/callback-compile-20261212.json)；不含完整工程打包与设备运行验证）。
- **2026-11-16，Pixel 4 XL / Android 11（API 30）** *（历史 `v0.1.1` 基线记录；不验证 `v0.3.0-preview.1`）*：使用 HBuilderX 5.07 自定义基座实测。未监听时回调为 0，开启后连续收到两次 `DEMO-0001`，停止后计数保持 2，重新监听后增至 3，切到后台再返回后模拟扫码仍保持 3。已核对手机上安装的 APK 与本地自定义基座 SHA-256 一致。

### 历史真机验证留证（`v0.1.1` 基线）

<img src="docs/images/pixel-4-xl-callback.png" width="260" alt="Pixel 4 XL 上的历史 v0.1.1 Android SDK 回调示例，显示最近条码 DEMO-0001 和收到原生 SDK 回调">

上图为 **2026-11-16 在 Pixel 4 XL 真机上留存的 `v0.1.1` 历史即时回调基线截图**（非 `v0.3.0-preview.1` 真机结果）；后续 **v0.2.x** 在同一页面补充了「延时模拟扫码」与独立[AAR 替换示例](docs/replace-aar.md)，而 **v0.3.0-preview.1** 的真机桥接验收需另行打包自定义基座并绑定候选 SHA 单独记录。

## 开源许可

提交问题或改动前请阅读[贡献指南](CONTRIBUTING.md)。

示例源码使用 [MIT](LICENSE)。Gradle Wrapper 使用文件中标明的 Apache-2.0 许可。如果你接入自己的 SDK，请按该 SDK 的许可交付依赖。
