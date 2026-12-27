# 回调派发说明与验证边界 / Callback delivery notes (v0.3.0)

`v0.3.0`（由 `v0.3.0-preview.1` 晋升稳定版）为已知的 `DemoScanListener.onScan(String): void`
增加 UTS 平台主线程派发与实际交付时的订阅检查。目标是 **uni-app Vue 3 Android /
HBuilderX 5.07**；不声称支持 uni-app x 运行时。该版本改变回调的交付时机为异步，
因此晋升为 0.3 次版本。既有 Java SDK 的 2 秒工作线程、订阅 ID 与停止逻辑保留。

桥保留 `@UTSJS.keepAlive`。每次成功注册捕获订阅编号；在
`UTSAndroid.getDispatcher("main").async` 的闭包内核对编号和接收方，随后调用回调。
`stopScan()` 先失效编号、释放接收方，再调用原有 `scanner.stop()`。页面的
`onHide(stop)` 和 `onUnload(stop)` 保留。因此排队后停止、停止再用同一个接收函数
订阅、隐藏或卸载页面，都应丢弃旧任务。重复注册返回 false 且保留当前有效订阅。
SDK 与接收方异常没有被捕获或吞掉。

[DCloud Android 线程说明](https://doc.dcloud.net.cn/uni-app-x/plugin/uts-for-android.html#_2-4-线程环境差异)
区分 uni-app 默认桥线程与 uni-app x 默认 main 线程，并提供主线程派发写法。
[UTSAndroid API](https://doc.dcloud.net.cn/uni-app-x/uts/utsandroid.html#getdispatcher)
在 2026-12-12 读取时已将 getDispatcher 标为废弃、建议 createWorker。本实现固定在
已有 5.07 工具链，不升级全局环境，也不把原生 Handler 当成通用桥接方法。

本地观察到的组件版本：about 插件 `5.07.2026041006`、UTS 编译器
`5.07.2026031018.5705`、可执行文件 FileVersion `5.05.2026033004`、Android UTS
开发插件 `1.4.9-2026011015`。这些是分开记录的观察值，不能拼成一个“最新版”。

## 本地检查

原有 Java 测试检查真实 Java 工作线程、持续回调、停止及同一监听器重新订阅。
新增检查使用 Node（本轮为 22.14.0），不需要安装 npm 包：

```sh
node tests/callback_delivery.cjs demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts onScan stopScan stopScan onScan demo/pages/index/index.vue
```

脚本只去除这些已知文件的少量 UTS 类型语法后运行实际源闭包，使用确定性模拟调度器。
它检查工作队列发出的结果在模拟 main 队列交付、顺序与参数、停止后排队结果、同一
接收函数重订阅、实际页面 hide/unload 钩子，以及 SDK/接收方异常。CI 同时运行原有
Java/AAR 构建检查与该脚本。它不是通用 UTS 解释器。

这些测试是 **Java 与源模板/模拟调度证据**，不等于 HBuilderX 编译、Android 实际
主线程、JS 桥、设备接受或“彻底消除闪退”。历史 Pixel 4 XL / v0.1.1 即时回调记录
不覆盖本次新增闭包。后续编译与设备结果必须绑定实际候选 SHA、工具链和工件另行记录。

2026-12-12 另行完成有限编译核验：独立复制的 starter 模块与 aar2uts 生成的源码
fixture 插件，均通过真实 UTS→Kotlin 及既有 Kotlin 编译器配合真实 uni-app 运行时
JAR 的类型编译，四个阶段均退出 0。[编译记录](callback-compile-20261212.json)绑定
源候选、UTS/JAR 哈希与分开记录的工具链版本。它只覆盖这两个模块/类型编译场景；
没有运行完整 HBuilderX 工程打包、APK 安装、JS↔UTS 桥、设备调度或 ARM/16KB 验证。

## 后续实机验收场景（本轮未执行）

用同一份源码构建 AAR 与自定义基座，记录 AAR/APK SHA-256、实际工具链及线程日志。
连续模拟两次应依次收到两次；延时模拟请求应在约 2 秒后收到一次。在已进入 UTS
派发队列后停止、停止并重新订阅或触发隐藏/卸载，旧结果必须保持不送出；随后新订阅
的新请求仍能收到。这个排队窗口需要调试断点或受控场景，单凭等待 2 秒前停止只能
覆盖原 Java SDK 取消层，不能证明新增交付时检查。还需单独核对真实桥接、重复注册
和异常可观察性，不能用最终页面计数推断所有层都已验证。

English: `v0.3.0` (promoted from `v0.3.0-preview.1`) adds platform main dispatch
and a subscription / receiver check inside queued delivery for the known void/String
listener. Java/source/mock scheduler tests do not establish full HBuilderX packaging
or actual Android/JS bridge behavior. Existing historical device results apply only to
their original versions. This release is scoped to the observed uni-app Vue 3
Android / 5.07 component set, with no uni-app x runtime claim.
