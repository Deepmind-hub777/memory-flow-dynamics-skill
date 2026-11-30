#!/usr/bin/env python3
"""10 分钟案例：一次把「淤塞」和「明文密钥」两件事同时演示掉。

跑三件事，每件都以公开版基线为判据（对不上就停，不调参数凑）：

1. 基线复现：交错排程（默认 `--stagger`）生成事件流，
   断言 71 行 + sha256 `31531e32…`，即公开仓文档写的基线。
2. 淤塞对照：同一批语料切到 `--no-stagger`（replay 批量回放通道），
   看五条河道 `C_den` 从 0.5000–0.6667 抬到 1.0000、`gold_hist` 出现 `clogged:1`。
3. G1 拦截：现场生成一份埋了 24 位假令牌的 .docx，跑 `--scan-file`，
   断言 `BLOCKED_CREDENTIAL`、`admitted_events=0`，且令牌串不回显。

用法（在仓库根目录）：
    python3 examples/case-clogged-and-leak/run_case.py

只读核心文件，不做任何写入；所有产物落在临时目录，跑完即弃。
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_demo_docs  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
SANDBOX = REPO_ROOT / "scripts" / "wuxing_sandbox.py"

EXPECT_LINES = 71
EXPECT_STAGGER_SHA = "31531e32e003866b02f5779842111bc857c536c9db9b6dd5d4e833476cddae1b"
NOTE_REPLAY_SHA = "a42608bd03aed6afe05b7967fcc0cb706cf302e6f1cbfc398c41ca1958638e9e"


def run_sandbox(work: Path, args: list[str]) -> tuple[str, dict]:
    proc = subprocess.run(
        [sys.executable, str(SANDBOX), *args],
        cwd=work,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise SystemExit(
            "沙盘执行失败：\n" + (proc.stderr.strip() or proc.stdout.strip())
        )
    out = proc.stdout
    brace = out.find("{")
    payload = json.loads(out[brace:]) if brace >= 0 else {}
    return out, payload


def fmt_cden(v: float) -> str:
    return f"{v:.4f}"


def main() -> int:
    failures: list[str] = []
    if not SANDBOX.exists():
        print(f"找不到 {SANDBOX}，请在仓库根目录运行。")
        return 2

    work = Path(tempfile.mkdtemp(prefix="mfd_case_"))
    try:
        (work / "simulation" / "events").mkdir(parents=True, exist_ok=True)

        print("=" * 66)
        print("步骤 1 / 3 · 基线复现（交错排程，默认通道）")
        print("=" * 66)
        _, st = run_sandbox(
            work, ["--out", "simulation/events/wuxing_events.jsonl"]
        )
        sha_st = st.get("out_sha256", "")
        lines_st = st.get("out_lines", -1)
        print(f"  行数      : {lines_st}   （期望 {EXPECT_LINES}）")
        print(f"  sha256    : {sha_st[:16]}…  （期望 {EXPECT_STAGGER_SHA[:16]}…）")
        if lines_st != EXPECT_LINES:
            failures.append(f"交错通道行数 {lines_st} != {EXPECT_LINES}")
        if sha_st != EXPECT_STAGGER_SHA:
            failures.append("交错通道 sha256 与公开版基线不一致")

        print()
        print("=" * 66)
        print("步骤 2 / 3 · 淤塞对照（交错 vs 批量回放）")
        print("=" * 66)
        _, rp = run_sandbox(
            work, ["--no-stagger", "--out", "simulation/events/wuxing_replay.jsonl"]
        )
        if rp.get("out_sha256") != NOTE_REPLAY_SHA:
            print(f"  提示：回放通道 sha256={str(rp.get('out_sha256'))[:16]}… 与测试机记录不同"
                  "（不影响结论，只作留痕）")
        print(f"  {'河道':<6}{'交错 C_den':>12}{'回放 C_den':>12}   {'交错 gold':<22}{'回放 gold'}")
        for el in ("WOOD", "FIRE", "EARTH", "METAL", "WATER"):
            s_el = st["active_channel"]["per_element"][el]
            r_el = rp["replay_channel_cden"][el]
            print(
                f"  {el:<6}{fmt_cden(s_el['C_den']):>12}{fmt_cden(r_el['C_den']):>12}   "
                f"{json.dumps(s_el['gold_hist'], ensure_ascii=False):<22}"
                f"{json.dumps(r_el['gold_hist'], ensure_ascii=False)}"
            )
            if r_el["C_den"] != 1.0 or r_el["gold_hist"].get("clogged", 0) != 1:
                failures.append(f"回放通道 {el} 未复现 C_den=1.0 / clogged:1")
            if s_el["gold_hist"].get("clogged", 0) != 0:
                failures.append(f"交错通道 {el} 出现 clogged（不该出现）")
        print()
        print("  读法：交错通道 METAL=0.5000、其余 0.6667，gold 只有 normal:44 —— 河道是疏的；")
        print("        切到批量回放，五条河道全部 1.0000，并冒出 clogged:1 / normal:16 —— 同轮把原子")
        print("        堆进同一条河道，连出了完全图。淤塞是排程造出来的，不是语料本身坏了。")

        print()
        print("=" * 66)
        print("步骤 3 / 3 · G1 凭证闸门（干净件应放行，埋令牌件应拦截）")
        print("=" * 66)
        demo = make_demo_docs.build(work / "inbox")
        _, g1 = run_sandbox(
            work, ["--scan-file", str(demo["clean"]), "--scan-file", str(demo["leak"])]
        )
        scans = g1.get("g1_scans", [])
        for rep in scans:
            print(
                f"  {rep['file']:<18} status={rep['status']:<20} "
                f"admitted_events={rep['admitted_events']} detail={rep['detail']}"
            )
        leak_rep = next((r for r in scans if r["file"] == demo["leak"].name), {})
        clean_rep = next((r for r in scans if r["file"] == demo["clean"].name), {})
        if leak_rep.get("status") != "BLOCKED_CREDENTIAL":
            failures.append("埋令牌的 .docx 未被 G1 拦截")
        if leak_rep.get("admitted_events") != 0:
            failures.append("被拦截文件仍有事件入流")
        if clean_rep.get("status") != "CLEAN":
            failures.append("干净文件被误伤")
        raw_stdout = json.dumps(g1, ensure_ascii=False)
        if demo["token"] in raw_stdout:
            failures.append("令牌串被回显到输出里")
        print(f"  令牌回显检查: {'未回显（只写 <REDACTED>）' if demo['token'] not in raw_stdout else '失败——令牌被打印'}")

        print()
        print("=" * 66)
        if failures:
            print("结果：FAIL —— 下面几条对不上，停下查，不要调参数凑：")
            for f in failures:
                print(f"  - {f}")
            return 1
        print("结果：PASS —— 71 行 / 基线 sha 一致；回放通道五河道 C_den=1.0、clogged:1；")
        print("      G1 拦下埋令牌 .docx 且 0 事件入流、令牌未回显；干净件正常放行。")
        print("边界：本案例只证明「入口闸门 + 排程 + 可复现」成立，不证明任何内容的准确性。")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
