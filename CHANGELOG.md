# Changelog

Dates are GitHub Release publication dates in UTC.

## Unreleased

## [v0.3.0](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.3.0) - 2026-12-27

*(Promoted from `v0.3.0-preview.1`; full HBuilderX project packaging, live JS↔UTS runtime bridge, and physical-device acceptance for `v0.3.0` remain unverified and separate from historical `v0.1.1` / `v0.2.1` Pixel 4 XL device records.)*

- Promote the async main-thread callback delivery release from `v0.3.0-preview.1` to stable `v0.3.0` (`demo/manifest.json` `versionName: "0.3.0"`, `demo/uni_modules/ljh-sdk-starter/package.json` `version: "0.3.0"`), coordinated with sister tool [`aar2uts v0.5.0`](https://github.com/LeeJUNhao791/aar2uts/releases/tag/v0.5.0).
- Dispatch the known `DemoScanListener.onScan(String): void` callback via `UTSAndroid.getDispatcher("main").async`, re-checking the captured subscription ID and active receiver inside queued delivery and invalidating before `scanner.stop()` while preserving `@UTSJS.keepAlive`, Java worker cancellation, and Vue 3 `onHide`/`onUnload` cleanup (scoped to uni-app Vue 3 Android / observed HBuilderX 5.07 toolchain; delivery timing is asynchronous). [#8](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/8)
- Add deterministic offline mock-dispatcher regressions (`tests/callback_delivery.cjs`) to CI (`.github/workflows/android-aar.yml`), plus the 2026-12-12 scoped 2-module UTS→Kotlin & K2JVMCompiler compilation record (`docs/callback-compile-20261212.json`) and delivery boundary guide (`docs/callback-delivery.md`). [#8](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/8)
- Add community conduct and private security reporting policies (`CODE_OF_CONDUCT.md`, `SECURITY.md`). [#9](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/9)
- Add reproducible 15-second offline verification demo assets (`docs/images/uts-v03-demo.gif`, `docs/images/uts-v03-flow.svg`, `docs/images/uts-v03-transcript.txt`, `scripts/render_v03_demo.py`) and aligned bilingual READMEs (`README.md` and `README.en.md` with stable release badges and honest verification boundaries).

## [v0.3.0-preview.1](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.3.0-preview.1) - 2026-12-12

*(Source preview; full HBuilderX project packaging, JS↔UTS runtime bridge, and physical-device acceptance remain unverified and separate from historical `v0.1.1` / `v0.2.1` device records.)*

- Dispatch the known void/String scan callback with the uni-app Android/5.07 platform main dispatcher, checking the captured subscription token and receiver inside queued delivery. Invalidate before native stop; retain keepAlive, native worker cancellation and page hide/unload cleanup.
- Add deterministic source/mock scheduler regressions and CI coverage for ordered delivery, duplicate registration, stop/restart with a reused receiver, queued unload and observable errors. Delivery timing becomes asynchronous, so this is a new preview rather than a claim of already verified device compatibility.
- Keep historical device records scoped to their original releases. New HBuilderX/Android/JS bridge and physical-device acceptance remain separate evidence.

## [v0.2.3](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.2.3) - 2026-12-01

- Refresh release links and add contribution guidance for Android AAR checks. [#3](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/3)
- Add a GitHub bug report form. [#4](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/4)
- Add a pull request template that distinguishes AAR/Java checks, UTS compilation, and actual Android device checks. [#5](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/5)
- Add the release changelog covering `v0.2.2` and earlier releases. [#6](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/pull/6)
- Cross-link the sister tool [aar2uts](https://github.com/LeeJUNhao791/aar2uts) in both the Chinese and English READMEs.

## [v0.2.2](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.2.2) - 2026-11-22

- Add the English quickstart for the UTS plugin and Android AAR examples.
- Correct DCloud links for persistent callbacks and running an Android custom base. This is a documentation release.

## Earlier releases

- [v0.2.1](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.2.1)
- [v0.2.0](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.2.0)
- [v0.1.1](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.1.1)
- [v0.1.0](https://github.com/LeeJUNhao791/uniapp-uts-sdk-starter/releases/tag/v0.1.0)
