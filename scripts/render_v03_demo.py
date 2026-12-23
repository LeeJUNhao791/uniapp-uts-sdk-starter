#!/usr/bin/env python3
"""Run offline v0.3.0-preview.1 verification checks and render a 15-second demo GIF + transcript.

Scope (100% offline — no HBuilderX UI run, no Gradle APK packaging, no Android device/emulator):
  1. `node tests/callback_delivery.cjs` on the actual UTS bridge (`index.uts`) and Vue 3 page (`index.vue`)
     using a deterministic mock `UTSAndroid.getDispatcher("main").async` scheduler.
  2. Real JDK 17 compilation (`javac`) and execution (`java`) of:
     - `DemoScannerTest` (real 2-second `demo-scan-worker` thread, duplicate reject, stop & restart)
     - `TextCheckerTest` (standalone AAR replacement example, empty-input & UTF-16 length checks)
  3. Public manifest check (`demo/manifest.json` `appid == ""`) and reading the recorded scoped
     UTS->Kotlin / Kotlin type-compile evidence (`docs/callback-compile-20261212.json`).

Pass `--write-assets` (requires Pillow locally) to regenerate:
  - `docs/images/uts-v03-demo.gif`
  - `docs/images/uts-v03-transcript.txt`
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

_HOME_USER = Path.home().name
FORBIDDEN_PATTERNS = tuple(
    p
    for p in (
        re.compile(re.escape(_HOME_USER), re.IGNORECASE) if _HOME_USER and len(_HOME_USER) > 2 else None,
        re.compile(r"[A-Za-z]:\\"),
        re.compile(r"(?:/Users/|/home/)"),
        re.compile(r"(?:ghp_|github_pat_|sk-|AKIA|AIza|xoxb-)[A-Za-z0-9_]+"),
    )
    if p is not None
)


def _assert_sanitized(text: str, label: str) -> None:
    for pattern in FORBIDDEN_PATTERNS:
        match = pattern.search(text)
        if match:
            raise RuntimeError(f"Unsanitized token found in {label}: {match.group(0)!r}")


def _find_jdk_bins(jdk_override: str | None) -> tuple[str, str]:
    candidates: list[Path] = []
    if jdk_override:
        candidates.append(Path(jdk_override))
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        candidates.append(Path(java_home))
    home = Path.home()
    jdks_dir = home / ".jdks"
    if jdks_dir.is_dir():
        for entry in sorted(jdks_dir.iterdir()):
            if "17" in entry.name and (entry / "bin").is_dir():
                candidates.append(entry)
        for entry in sorted(jdks_dir.iterdir()):
            if (entry / "bin").is_dir():
                candidates.append(entry)

    exe_suffix = ".exe" if os.name == "nt" else ""
    for root in candidates:
        javac = root / "bin" / f"javac{exe_suffix}"
        java = root / "bin" / f"java{exe_suffix}"
        if javac.is_file() and java.is_file():
            return str(javac), str(java)

    javac_path = shutil.which("javac")
    java_path = shutil.which("java")
    if javac_path and java_path:
        return javac_path, java_path

    raise RuntimeError("JDK (`javac` and `java`) not found. Set JAVA_HOME or pass --jdk.")


def _run_node_callback_check() -> dict[str, Any]:
    cmd = [
        "node",
        "tests/callback_delivery.cjs",
        "demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts",
        "onScan",
        "stopScan",
        "stopScan",
        "onScan",
        "demo/pages/index/index.vue",
    ]
    ver_proc = subprocess.run(
        ["node", "--version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    started = time.perf_counter()
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if proc.returncode != 0:
        raise RuntimeError(f"callback_delivery.cjs failed:\n{proc.stdout}\n{proc.stderr}")
    stdout = proc.stdout.strip()
    assert stdout.startswith("PASS "), stdout
    return {
        "node_version": ver_proc.stdout.strip(),
        "exit_code": proc.returncode,
        "elapsed_ms": elapsed_ms,
        "stdout": stdout,
    }


def _run_java_test(
    javac_bin: str,
    java_bin: str,
    name: str,
    sources: list[Path],
    main_class: str,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix=f"uts_starter_{name}_") as tmp_dir:
        started = time.perf_counter()
        comp = subprocess.run(
            [javac_bin, "--release", "8", "-d", tmp_dir, *(str(p) for p in sources)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if comp.returncode != 0:
            raise RuntimeError(f"javac failed for {name}:\n{comp.stdout}\n{comp.stderr}")
        run = subprocess.run(
            [java_bin, "-cp", tmp_dir, main_class],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        if run.returncode != 0:
            raise RuntimeError(f"java failed for {name}:\n{run.stdout}\n{run.stderr}")
        stdout = run.stdout.strip()
        assert stdout.startswith("PASS "), stdout
    return {
        "name": name,
        "main_class": main_class,
        "exit_code": run.returncode,
        "elapsed_ms": elapsed_ms,
        "stdout": stdout,
    }


def _read_jdk_version(javac_bin: str) -> str:
    proc = subprocess.run(
        [javac_bin, "-version"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    out = (proc.stdout or proc.stderr).strip()
    return out.splitlines()[0] if out else "javac"


def _check_public_manifest() -> dict[str, Any]:
    manifest_path = ROOT / "demo/manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    appid = data.get("appid")
    if appid != "":
        raise RuntimeError(f"Public AppID in demo/manifest.json must be empty, got {appid!r}")
    return {"appid": appid, "name": data.get("name", ""), "vueVersion": data.get("vueVersion", "")}


def _load_compile_evidence() -> dict[str, Any]:
    path = ROOT / "docs/callback-compile-20261212.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _render_gif(
    gif_path: Path,
    node_res: dict[str, Any],
    scanner_res: dict[str, Any],
    text_res: dict[str, Any],
    manifest_res: dict[str, Any],
    compile_ev: dict[str, Any],
    jdk_ver: str,
) -> None:
    from PIL import Image, ImageDraw, ImageFont

    width, height = 960, 440
    font_candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]
    bold_candidates = [
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ]

    def load_font(paths: list[str], size: int) -> Any:
        for fp in paths:
            if Path(fp).exists():
                return ImageFont.truetype(fp, size)
        return ImageFont.load_default()

    font = load_font(font_candidates, 14)
    font_bold = load_font(bold_candidates, 14)
    font_title = load_font(bold_candidates, 14)
    font_small = load_font(font_candidates, 13)

    c_bg = "#0b1020"
    c_chrome = "#111933"
    c_border = "#253252"
    c_text = "#e2e8f0"
    c_muted = "#94a3b8"
    c_cyan = "#38bdf8"
    c_green = "#34d399"
    c_amber = "#fbbf24"
    c_purple = "#c084fc"

    # Scene 1: Deterministic main-thread callback delivery check (Node)
    scene1_cmd: list[tuple[str, bool, str]] = [
        (c_cyan, True, "$ node tests/callback_delivery.cjs \\"),
        (c_cyan, True, "    demo/.../app-android/index.uts onScan stopScan stopScan onScan \\"),
        (c_cyan, True, "    demo/pages/index/index.vue"),
    ]
    node_out = node_res["stdout"]
    split_at = node_out.find(", stop/restart")
    if split_at != -1:
        node_line_1 = node_out[: split_at + 1]
        node_line_2 = node_out[split_at + 2 :]
    else:
        node_line_1, node_line_2 = node_out, ""
    scene1_body: list[tuple[str, bool, str]] = [
        (c_muted, False, f"# Runtime: Node {node_res['node_version']} (mock UTSAndroid.getDispatcher('main').async)"),
        (c_text, False, "  [ok] worker emit queued (0 inline calls) -> drain() delivers on 'main'"),
        (c_text, False, "  [ok] stopScan() bumps activeSubscriptionId before scanner.stop()"),
        (c_text, False, "  [ok] stop + restart with same receiver drops stale queued callback"),
        (c_text, False, "  [ok] Vue onHide/onUnload drop queued tasks; SDK/receiver errors throw"),
        (c_muted, False, ""),
        (c_green, True, f"[exit {node_res['exit_code']}] ({node_res['elapsed_ms']:.0f} ms) {node_line_1}"),
        (c_green, True, f"         {node_line_2}" if node_line_2 else ""),
    ]
    scene1_body = [row for row in scene1_body if row[2] or row[0] == c_muted]

    # Scene 2: Real Java SDK worker thread + TextChecker replacement + manifest check
    scene2_head: list[tuple[str, bool, str]] = [
        (c_cyan, True, f"$ {jdk_ver} --release 8 -> DemoScannerTest & TextCheckerTest"),
    ]
    scene2_body: list[tuple[str, bool, str]] = [
        (c_text, False, "  DemoScannerTest: 2s daemon worker, dup reject, stop/restart cancel"),
        (c_green, True, f"  [exit {scanner_res['exit_code']}] ({scanner_res['elapsed_ms']/1000.0:.2f}s) {scanner_res['stdout']}"),
        (c_muted, False, ""),
        (c_text, False, "  TextCheckerTest: 'hello'->5, ''/null->EMPTY_INPUT, UTF-16 surrogate"),
        (c_green, True, f"  [exit {text_res['exit_code']}] ({text_res['elapsed_ms']:.0f} ms) {text_res['stdout']}"),
        (c_muted, False, ""),
        (c_cyan, True, "$ python -c \"assert json.load(open('demo/manifest.json'))['appid'] == ''\""),
        (c_green, True, f"  [exit 0] public appid={manifest_res['appid']!r} (Vue {manifest_res['vueVersion']}, clean for public repo)"),
        (c_muted, False, "  Note: Android AAR packaging uses Gradle in CI & local Android SDK 35."),
    ]

    # Scene 3: Recorded 2026-12-12 scoped compile evidence & honest verification boundary
    starter_scene = compile_ev["scenes"][0]
    fixture_scene = compile_ev["scenes"][1]
    bounds = compile_ev["boundaries"]
    uts_ver = compile_ev["toolchain"]["uts_compiler_plugin"]
    scene3: list[tuple[str, bool, str]] = [
        (c_cyan, True, "$ cat docs/callback-compile-20261212.json  # Scoped HBuilderX 5.07 compile"),
        (c_purple, False, f"  toolchain: uts_compiler={uts_ver}, K2JVMCompiler (target 1.8)"),
        (
            c_green,
            True,
            f"  [PASS] {starter_scene['id']:<30} to_kotlin={starter_scene['to_kotlin_exit']}  kotlin_compile={starter_scene['kotlin_type_compile_exit']}",
        ),
        (
            c_green,
            True,
            f"  [PASS] {fixture_scene['id']:<30} to_kotlin={fixture_scene['to_kotlin_exit']}  kotlin_compile={fixture_scene['kotlin_type_compile_exit']}",
        ),
        (c_muted, False, ""),
        (c_amber, True, "Honest Verification Boundary (v0.3.0-preview.1):"),
        (
            c_amber,
            False,
            f"  full_hbuilderx_build={json.dumps(bounds['full_hbuilderx_project_build_verified'])}  apk_packaging={json.dumps(bounds['apk_packaging_verified'])}  device_verified={json.dumps(bounds['device_verified'])}",
        ),
        (
            c_amber,
            False,
            f"  js_uts_bridge_runtime={json.dumps(bounds['js_uts_bridge_runtime_verified'])}  android_dispatch_runtime={json.dumps(bounds['android_dispatch_runtime_verified'])}",
        ),
        (c_muted, False, ""),
        (c_cyan, False, "Offline verification only — historical v0.1.1 Pixel 4 XL screenshot does not"),
        (c_cyan, False, "validate v0.3.0-preview.1. Build a custom debug base to verify on hardware."),
    ]

    # 12 frames totaling exactly 15,000 ms
    frame_specs: list[tuple[str, list[tuple[str, bool, str]], int, float]] = [
        ("1/3 Mock Main Dispatch", scene1_cmd, 900, 0.08),
        ("1/3 Mock Main Dispatch", scene1_cmd + scene1_body[:3], 1300, 0.20),
        ("1/3 Mock Main Dispatch", scene1_cmd + scene1_body[:5], 1300, 0.32),
        ("1/3 Mock Main Dispatch", scene1_cmd + scene1_body, 2000, 0.44),
        ("2/3 Java SDK & Manifest", scene2_head + scene2_body[:2], 1100, 0.54),
        ("2/3 Java SDK & Manifest", scene2_head + scene2_body[:5], 1200, 0.64),
        ("2/3 Java SDK & Manifest", scene2_head + scene2_body, 2200, 0.74),
        ("3/3 Compile & Boundary", scene3[:2], 900, 0.80),
        ("3/3 Compile & Boundary", scene3[:4], 1200, 0.88),
        ("3/3 Compile & Boundary", scene3[:8], 1100, 0.94),
        ("3/3 Compile & Boundary", scene3, 1800, 1.00),
    ]
    assert sum(spec[2] for spec in frame_specs) == 15_000, sum(spec[2] for spec in frame_specs)

    frames: list[Image.Image] = []
    durations: list[int] = []
    probe_img = Image.new("RGB", (width, height), c_bg)
    probe_draw = ImageDraw.Draw(probe_img)
    max_text_w = width - 56

    for stage_label, lines, duration_ms, progress in frame_specs:
        img = Image.new("RGB", (width, height), c_bg)
        draw = ImageDraw.Draw(img)

        draw.rounded_rectangle(
            [(8, 8), (width - 9, height - 9)], radius=14, fill=c_bg, outline=c_border, width=2
        )
        draw.rounded_rectangle([(10, 10), (width - 11, 48)], radius=12, fill=c_chrome)
        draw.rectangle([(10, 34), (width - 11, 48)], fill=c_chrome)
        draw.line([(10, 48), (width - 11, 48)], fill=c_border, width=1)

        draw.ellipse([(26, 23), (38, 35)], fill="#ef4444")
        draw.ellipse([(46, 23), (58, 35)], fill="#f59e0b")
        draw.ellipse([(66, 23), (78, 35)], fill="#10b981")

        draw.text(
            (96, 21),
            "uniapp-uts-sdk-starter v0.3.0-preview.1 — Offline Verification",
            fill=c_text,
            font=font_title,
        )
        pill_w = 228
        draw.rounded_rectangle(
            [(width - pill_w - 22, 17), (width - 22, 41)],
            radius=10,
            fill="#1e293b",
            outline="#334155",
        )
        draw.text((width - pill_w - 10, 22), stage_label, fill=c_cyan, font=font_small)

        y = 66
        line_h = 28
        for color, is_bold, text in lines:
            _assert_sanitized(text, "GIF frame line")
            fnt = font_bold if is_bold else font
            if text and probe_draw.textlength(text, font=fnt) > max_text_w:
                raise RuntimeError(f"Line overflows GIF width ({max_text_w}px): {text!r}")
            draw.text((28, y), text, fill=color, font=fnt)
            y += line_h

        bar_y = height - 28
        draw.rounded_rectangle([(28, bar_y), (width - 28, bar_y + 8)], radius=4, fill="#1e293b")
        fill_w = max(12, int((width - 56) * progress))
        bar_color = c_green if progress >= 0.85 else (c_amber if progress >= 0.50 else c_cyan)
        draw.rounded_rectangle([(28, bar_y), (28 + fill_w, bar_y + 8)], radius=4, fill=bar_color)

        frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=96))
        durations.append(duration_ms)

    gif_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        gif_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run offline v0.3.0-preview.1 verification checks and optionally render demo GIF/transcript."
    )
    parser.add_argument(
        "--write-assets",
        action="store_true",
        help="Write docs/images/uts-v03-demo.gif and docs/images/uts-v03-transcript.txt (requires Pillow).",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Optional output directory for --write-assets (defaults to docs/images).",
    )
    parser.add_argument(
        "--jdk",
        default=None,
        help="Optional path to a local JDK home containing bin/javac and bin/java.",
    )
    args = parser.parse_args(argv)

    javac_bin, java_bin = _find_jdk_bins(args.jdk)
    jdk_ver = _read_jdk_version(javac_bin)

    node_res = _run_node_callback_check()
    scanner_sources = sorted(
        list((ROOT / "android-sdk/src/main/java/io/github/leejunhao791/utssdkstarter").glob("*.java"))
        + list((ROOT / "android-sdk/src/test/java/io/github/leejunhao791/utssdkstarter").glob("*.java"))
    )
    scanner_res = _run_java_test(
        javac_bin,
        java_bin,
        "DemoScannerTest",
        scanner_sources,
        "io.github.leejunhao791.utssdkstarter.DemoScannerTest",
    )
    text_sources = sorted(
        list((ROOT / "android-sdk/text-check/src/main/java/io/github/leejunhao791/textcheck").glob("*.java"))
        + list((ROOT / "android-sdk/text-check/src/test/java/io/github/leejunhao791/textcheck").glob("*.java"))
    )
    text_res = _run_java_test(
        javac_bin,
        java_bin,
        "TextCheckerTest",
        text_sources,
        "io.github.leejunhao791.textcheck.TextCheckerTest",
    )
    manifest_res = _check_public_manifest()
    compile_ev = _load_compile_evidence()

    transcript_lines = [
        "=== uniapp-uts-sdk-starter v0.3.0-preview.1 offline verification transcript ===",
        "Scope: deterministic Node mock-dispatcher test on actual UTS/Vue sources, real Java",
        "       DemoScannerTest & TextCheckerTest runs, public manifest check, and recorded",
        "       2026-12-12 scoped UTS->Kotlin / Kotlin type-compile evidence.",
        "Excluded: Gradle Android AAR packaging, full HBuilderX project packaging, APK install,",
        "          live JS<->UTS Android runtime bridge, and physical-device execution.",
        "",
        "[1/4] node tests/callback_delivery.cjs demo/uni_modules/ljh-sdk-starter/utssdk/app-android/index.uts onScan stopScan stopScan onScan demo/pages/index/index.vue",
        f"runtime: Node {node_res['node_version']}",
        f"exit={node_res['exit_code']} ({node_res['elapsed_ms']:.1f} ms)",
        node_res["stdout"],
        "",
        "[2/4] javac --release 8 + java io.github.leejunhao791.utssdkstarter.DemoScannerTest",
        f"compiler: {jdk_ver}",
        f"exit={scanner_res['exit_code']} ({scanner_res['elapsed_ms']:.1f} ms)",
        scanner_res["stdout"],
        "",
        "[3/4] javac --release 8 + java io.github.leejunhao791.textcheck.TextCheckerTest",
        f"compiler: {jdk_ver}",
        f"exit={text_res['exit_code']} ({text_res['elapsed_ms']:.1f} ms)",
        text_res["stdout"],
        "",
        "[4/4] Public manifest & recorded scoped compile evidence (docs/callback-compile-20261212.json)",
        f"demo/manifest.json: appid={manifest_res['appid']!r}, vueVersion={manifest_res['vueVersion']!r}",
        f"date_utc: {compile_ev['date_utc']} | uts_compiler_plugin: {compile_ev['toolchain']['uts_compiler_plugin']}",
        *(
            f"  scene={s['id']} to_kotlin_exit={s['to_kotlin_exit']} kotlin_type_compile_exit={s['kotlin_type_compile_exit']}"
            for s in compile_ev["scenes"]
        ),
        "boundaries: " + ", ".join(f"{k}={json.dumps(v)}" for k, v in compile_ev["boundaries"].items()),
        "",
    ]
    transcript = "\n".join(transcript_lines)
    _assert_sanitized(transcript, "transcript")
    print(transcript, end="")

    if args.write_assets:
        images_dir = Path(args.out_dir) if args.out_dir else (ROOT / "docs/images")
        images_dir.mkdir(parents=True, exist_ok=True)
        transcript_path = images_dir / "uts-v03-transcript.txt"
        gif_path = images_dir / "uts-v03-demo.gif"
        transcript_path.write_text(transcript, encoding="utf-8", newline="\n")
        _render_gif(gif_path, node_res, scanner_res, text_res, manifest_res, compile_ev, jdk_ver)
        print(f"Wrote {transcript_path.name} ({transcript_path.stat().st_size} bytes)")
        print(f"Wrote {gif_path.name} ({gif_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
