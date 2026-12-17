# uniapp-uts-sdk-starter

[English quickstart](README.en.md)

[![main 分支 Android AAR 构建](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml/badge.svg?branch=main)](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml)
[![发布版本](https://img.shields.io/github/v/release/LeeJUNhao791/uniapp-uts-sdk-starter?include_prereleases)](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases)
[![MIT 许可证](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

一个可从源码构建的 Android AAR、一个 uni-app UTS 插件和一个 Vue 3 示例页。点「模拟扫码」或「延时模拟扫码」，页面收到原生 AAR 回调并显示 `DEMO-0001`。示例无需 PDA、厂商 SDK 或网络服务。

面向 **uni-app Vue 3 的 Android App**，最低 Android SDK 配置为 23。示例只生成模拟条码，适合用来验证自己的 AAR 如何接进 uni-app。

[Android 图文上手指南](docs/android-quickstart.md) · [示例 AAR 构建检查](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/actions/workflows/android-aar.yml)

当前源码候选 **v0.3.0-preview.1** 新增[主线程派发与排队交付时检查](docs/callback-delivery.md)。
目标为 uni-app Vue 3 Android / 现有 HBuilderX 5.07；默认 Java 模拟 SDK 保留。本次
新增桥接已有 Java、源模板/模拟调度，以及两个限定模块的 UTS→Kotlin/类型编译证据；
完整工程打包与设备桥接未验证，下面的历史设备记录不覆盖此改动。

<img src="docs/images/pixel-4-xl-callback.png" width="260" alt="Pixel 4 XL 上的 Android SDK 回调示例，显示最近条码 DEMO-0001 和收到原生 SDK 回调">

上图演示 **v0.1.1** 基线的即时回调；**v0.2.x** 在同一页面补充了「延时模拟扫码」（异步延迟回调与过期订阅过滤）及独立 AAR 替换指南（见下文与 [AAR 替换示例](docs/replace-aar.md)）。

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

看到 `PASS DemoScanner lifecycle and callbacks` 后，`stageDemoAar` 会把 AAR 复制到
`demo/uni_modules/ljh-sdk-starter/utssdk/app-android/libs/`。再次执行同一命令会更新该文件。AAR 由仓库里的 Java 源码生成。

## 2. 在 Android App 中验收

按[图文上手指南](docs/android-quickstart.md)获取测试 AppID、制作 Android 自定义调试基座并运行到手机。基座运行后按下表验收。回调计数在当前页面内保留。

| 操作 | 预期结果 |
| --- | --- |
| 初次打开后直接点「模拟扫码」 | 计数保持 0 |
| 点「开始监听」，再点两次「模拟扫码」 | 计数达到 2，最近条码为 `DEMO-0001` |
| 点「停止监听」，再点「模拟扫码」 | 计数保持 2 |
| 重新开始监听，模拟扫码一次 | 计数达到 3 |
| 把 App 切到后台再回来，直接模拟扫码 | 计数保持 3，页面需要重新开始监听 |

重新打开示例页后，可以单独验证异步回调。

| 操作 | 预期结果 |
| --- | --- |
| 开始监听，点「延时模拟扫码」并等待 | 先显示「等待原生 SDK 回调」，约 2 秒后计数增至 1 |
| 再点「延时模拟扫码」，在结果返回前点「停止监听」或切到后台 | 等待超过 2 秒后，计数保持 1 |
| 开始监听，点「延时模拟扫码」，立即停止并重新开始监听 | 上一次请求到期后，计数保持 1。再次点「延时模拟扫码」，收到结果后计数增至 2 |

## 3. 换成你的 AAR 或 JAR

[跟做文本校验 AAR 替换示例](docs/replace-aar.md)。从干净副本替换依赖、UTS 接口和页面，最后在 Android 上确认 `hello` 返回长度 `5`，空输入返回 `EMPTY_INPUT`。

- [API 类型](demo/uni_modules/ljh-sdk-starter/utssdk/interface.uts) 定义 uni-app 页面能看到的方法和回调类型。
- [Android UTS 桥](demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts) 导入 Java 类，实现 SDK 的回调接口。
- [演示页](demo/pages/index/index.vue) 调用插件，并在页面隐藏和卸载时停止监听。

把你的 AAR/JAR 放到插件的 `utssdk/app-android/libs/`。如果 SDK 有 Maven 坐标，优先在 `app-android/config.json` 的 `dependencies` 中使用 Maven 依赖。按 SDK 文档补所需的权限、资源、混淆规则和依赖，再替换 UTS 桥里的类名、类型和生命周期方法。 [DCloud Android 原生配置](https://uniapp.dcloud.net.cn/plugin/uts-plugin.html#android%E5%B9%B3%E5%8F%B0%E5%8E%9F%E7%94%9F%E9%85%8D%E7%BD%AE)

### 配合姊妹工具 `aar2uts`

本仓库提供可运行 Gradle + HBuilderX + Vue 3 的最小起手项目与真机回调参考；如果你已有现成的第三方 `.aar` / `.jar`，可配合姊妹工具 [aar2uts](https://github.com/LeeJUNhao791/aar2uts)（纯 Python 3.11+ 标准库实现，静态检查与脚手架生成阶段无需 JDK 或 Gradle）辅助接入：

- **`aar2uts inspect <sdk.aar>`**：静态检查 `AndroidManifest.xml`（包名、`minSdkVersion`、权限、`<service>`/`<receiver>`）、JVM `.class` 公开方法与回调接口，以及 64 位 `.so` 的 16 KB ELF `PT_LOAD` 页对齐状态，并输出结构化 JSON 诊断。
- **`aar2uts generate <sdk.aar> --out <新插件目录> --plugin-id <插件ID>`**：按本仓库同一套 `@UTSJS.keepAlive` 与 `activeSubscriptionId` 过期订阅防护模式生成全新的 `utssdk` 初始插件脚手架（拒绝覆盖已存在的 `--out` 目录）。生成后仍需人工细化类型与原生配置，并按本仓库流程在 HBuilderX 中打 Android 自定义调试基座完成真机验证。

旧式插件通过 `uni.requireNativePlugin()` 获取模块，通常通过全局事件收结果。迁移后从 `uni_modules` 直接导入函数，原生结果经类型化回调送给页面。持续回调使用 `@UTSJS.keepAlive`。调用方应在一个页面会话里注册一次，并在离开时调用 `stopScan()`，释放原生 SDK 的监听器。 [DCloud 持续回调指南](https://uniapp.dcloud.net.cn/plugin/uts-plugin.html#keepalive)

`simulateDelayedScan()` 返回 `true` 表示请求已排队。结果由 Java 工作线程产生，并通过原有回调送回页面。Java 用订阅编号判断请求是否仍有效。页面也检查当前的订阅编号，以忽略已经进入 UTS 桥、但到达页面时已过期的结果。

预览桥在 UTS 主线程派发的闭包内再核对订阅编号与接收方；`stopScan()` 在停止原生
监听之前先失效旧队列任务。回调现在异步交付，停止、页面隐藏/卸载与重订阅场景详见
[派发说明及验证边界](docs/callback-delivery.md)。

如果能编译但手机收不到回调，依次核对 USB 调试、实际启动的基座、基座打包时间、AAR 是否是最新构建、Java 回调是否触发，以及页面是否已停止监听。

## 验证记录

- GitHub Actions：从干净检出构建两个示例 AAR、运行 Java 测试、核对扫码 AAR 副本并检查公开 AppID 为空。
- Windows / JDK 17 / Android SDK 35：Gradle 构建、AAR 复制及 Java 监听生命周期测试通过。
- HBuilderX 5.07：本地编译器生成 uni-app Android 页面资源及 Kotlin 桥，并复制了同一份 AAR。
- 2026-11-16，Pixel 4 XL / Android 11（API 30）：使用 HBuilderX 5.07 自定义基座实测。未监听时回调为 0，开启后连续收到两次 `DEMO-0001`，停止后计数保持 2，重新监听后增至 3，切到后台再返回后模拟扫码仍保持 3。已核对手机上安装的 APK 与本地自定义基座 SHA-256 一致。

## 开源许可

提交问题或改动前请阅读[贡献指南](CONTRIBUTING.md)。

示例源码使用 [MIT](LICENSE)。Gradle Wrapper 使用文件中标明的 Apache-2.0 许可。如果你接入自己的 SDK，请按该 SDK 的许可交付依赖。
