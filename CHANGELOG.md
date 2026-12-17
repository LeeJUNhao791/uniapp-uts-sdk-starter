# Changelog

Dates are GitHub Release publication dates in UTC.

## Unreleased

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
