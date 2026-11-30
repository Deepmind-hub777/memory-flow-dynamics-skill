#!/usr/bin/env python3
"""Ten-minute case: demonstrate clogging and a plaintext leaked credential in one run.

Three assertions, each held to the public-repo baseline (if a value does not match,
stop — never tune parameters to make it pass):

1. Baseline reproduction: default staggered scheduling must produce 71 lines with
   sha256 `31531e32…`, the baseline stated in the public repo docs.
2. Clogging comparison: same corpus on the replay channel (`--no-stagger`) pushes
   all five channels from C_den 0.5000–0.6667 to 1.0000 and raises `clogged:1`.
3. G1 interception: a generated .docx carrying a 24-char fake token must be
   `BLOCKED_CREDENTIAL` with `admitted_events=0`, and the token must never be echoed.

Usage (from the repository root):
    python3 examples/case-clogged-and-leak/run_case.py

Read-only on the core files; everything lands in a temporary directory and is discarded.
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
        print(f"Sandbox not found: {SANDBOX}. Run this from the repository root.")
        return 2

    work = Path(tempfile.mkdtemp(prefix="mfd_case_"))
    try:
        (work / "simulation" / "events").mkdir(parents=True, exist_ok=True)

        print("=" * 66)
        print("Step 1/3 · Baseline reproduction (staggered = default channel)")
        print("=" * 66)
        _, st = run_sandbox(
            work, ["--out", "simulation/events/wuxing_events.jsonl"]
        )
        sha_st = st.get("out_sha256", "")
        lines_st = st.get("out_lines", -1)
        print(f"  lines     : {lines_st}   (expected {EXPECT_LINES})")
        print(f"  sha256    : {sha_st[:16]}…  (expected {EXPECT_STAGGER_SHA[:16]}…)")
        if lines_st != EXPECT_LINES:
            failures.append(f"stagger channel line count {lines_st} != {EXPECT_LINES}")
        if sha_st != EXPECT_STAGGER_SHA:
            failures.append("stagger channel sha256 does not match the public baseline")

        print()
        print("=" * 66)
        print("Step 2/3 · Clogging comparison (stagger vs bulk replay)")
        print("=" * 66)
        _, rp = run_sandbox(
            work, ["--no-stagger", "--out", "simulation/events/wuxing_replay.jsonl"]
        )
        if rp.get("out_sha256") != NOTE_REPLAY_SHA:
            print(f"  note: replay sha256={str(rp.get('out_sha256'))[:16]}… differs from the test-machine record"
                  " (informational only, does not affect the conclusion)")
        print(f"  {'channel':<8}{'stagger C_den':>14}{'replay C_den':>13}   {'stagger gold':<22}{'replay gold'}")
        for el in ("WOOD", "FIRE", "EARTH", "METAL", "WATER"):
            s_el = st["active_channel"]["per_element"][el]
            r_el = rp["replay_channel_cden"][el]
            print(
                f"  {el:<8}{fmt_cden(s_el['C_den']):>14}{fmt_cden(r_el['C_den']):>13}   "
                f"{json.dumps(s_el['gold_hist'], ensure_ascii=False):<22}"
                f"{json.dumps(r_el['gold_hist'], ensure_ascii=False)}"
            )
            if r_el["C_den"] != 1.0 or r_el["gold_hist"].get("clogged", 0) != 1:
                failures.append(f"replay channel {el} failed to reproduce C_den=1.0 / clogged:1")
            if s_el["gold_hist"].get("clogged", 0) != 0:
                failures.append(f"stagger channel {el} shows clogged (should not)")
        print()
        print("  Reading: stagger = METAL 0.5000, others 0.6667, gold only normal:44 — channels are loose;")
        print("           switching to bulk replay pushes all five channels to 1.0000 and raises")
        print("           clogged:1 / normal:16 — atoms piled into one channel in one round form a")
        print("           complete graph. Clogging is manufactured by the scheduler, not by the corpus.")

        print()
        print("=" * 66)
        print("Step 3/3 · G1 credential gate (clean passes, leaked blocks)")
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
            failures.append("leaked .docx was not blocked by G1")
        if leak_rep.get("admitted_events") != 0:
            failures.append("blocked file still admitted events")
        if clean_rep.get("status") != "CLEAN":
            failures.append("clean file was blocked by mistake")
        raw_stdout = json.dumps(g1, ensure_ascii=False)
        if demo["token"] in raw_stdout:
            failures.append("token string was echoed into the output")
        print(f"  token echo check: {'not echoed (only <REDACTED>)' if demo['token'] not in raw_stdout else 'FAILED — token printed'}")

        print()
        print("=" * 66)
        if failures:
            print("RESULT: FAIL — these checks did not match. Stop and investigate; do not tune parameters to pass:")
            for f in failures:
                print(f"  - {f}")
            return 1
        print("RESULT: PASS — 71 lines / baseline sha match; replay channel five channels C_den=1.0, clogged:1;")
        print("        G1 blocked the leaked .docx with 0 events admitted and no token echo; clean file passed.")
        print("Boundary: this case proves only entry gate + scheduling + reproducibility, nothing about content accuracy.")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
