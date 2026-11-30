---
name: memory-flow-dynamics
description: "Memory-flow dynamics sandbox (记忆流动力学沙盘). Registry-driven: checks whether flow / sediment / clogging / connectivity readings are reproducible, and enforces the G1 credential gate. Use it to audit memory-governance conclusions, re-check readings in someone else's report, or test whether a corpus batch clogs the channels; do NOT use it to turn arbitrary PDFs into an event stream (it never parses source documents)."
---

# memory-flow-dynamics · Memory Flow Dynamics Sandbox

> English first; the Chinese original follows and is equivalent. The baseline numbers below are the same set in both versions. If prose ever disagrees, the numbers win.

## First Action on Load (Execution vs. Read-Only Mode)

Before answering, check your runtime environment and lock into one of two modes:

1. **Execution Mode** (shell access available AND `scripts/wuxing_sandbox.py` exists): Run `python3 scripts/wuxing_sandbox.py --self-test` first. Report actual terminal output and computed SHA-256 hashes. If any baseline value mismatches, stop immediately.
2. **Read-Only Audit Mode** (no shell access OR script not found): Explicitly state *"Read-only audit mode — no local script execution"* in your first sentence. Audit only the logs, metrics, or reports provided by the user against G1–G5 and `STUB_BIAS`. **NEVER recite, guess, or fabricate baseline SHA-256 hashes or `PASS` verdicts as if you ran the script.**

## Read this line first (most important)

The corpus is **registry-driven** (`CORPUS_REGISTRY` is hardcoded in `scripts/wuxing_sandbox.py`). **It does not parse PDFs and does not extract events.**

- What it answers: *"Given this already-registered corpus, are the dynamics conclusions correct, and can they be reproduced?"*
- What it cannot answer: *"What happens if I drop these new documents in?"*

The first thing any model must establish after loading this skill: **am I holding a registry, or raw files?** If raw files, build the ingest layer first (`pdftotext -layout` → extract anchors → events). Otherwise you will get a beautiful output while believing the system is connected end to end.

## Install

Drop the whole directory into the skill folder of any agent that supports `SKILL.md`, e.g.:

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cp -r memory-flow-dynamics-skill ~/.doubao/skills/memory-flow-dynamics   # or .agents/skills/
```

Python 3 standard library only: no third-party packages, no network calls, no credentials.

## When to use

- Re-auditing readings in a "memory governance / corpus sandbox" report to see if they are reproducible.
- Running the full-chain regression in this directory (`--self-test`).
- Health-checking a batch of new material at the entry gate (credentials, mojibake, out-of-bounds writes).
- Determining whether "same-round bulk writes" manufacture `clogged` channels.

## When NOT to use

- Need to actually ingest new PDFs / corpora into events → this skill does not cover the ingest layer; bring your own extractor.
- Need an "accuracy / zero-hallucination" promise → this repo makes no such claim. It only promises same-input-same-output, reproducible, auditable.

## Quick start

```bash
# 1) Full-chain regression (two runs must be byte-identical)
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2) Generate the event stream (must land under simulation/, otherwise it refuses to run)
python3 scripts/wuxing_sandbox.py --out simulation/events/wuxing_events.jsonl

# 3) Entry-gate health check (single file)
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx

# 4) Stagger vs replay channel comparison
python3 scripts/wuxing_sandbox.py --stagger      # on by default
python3 scripts/wuxing_sandbox.py --no-stagger   # force the replay channel
```

## Acceptance baseline (every line must match after any change)

| Item | Expected |
|---|---|
| Two `--self-test` runs | byte-identical |
| `scripts/wuxing_sandbox.py` | 41,970 B, sha256 `1f32725b61972d47…` |
| `simulation/events/wuxing_events.jsonl` | 71 lines, sha256 `31531e32e003866b…` |
| Stagger channel `C_den` | `per_element` 0.5–0.6667, `gold_hist` only `normal: 44`, no `clogged` |
| Replay channel `C_den` | 1.0, each of the five channels one round `clogged:1 / normal:16` |
| G1 hit case | `BLOCKED_CREDENTIAL`, `admitted_events=0`, token string occurs 0 times in any output |

If a number does not match: **stop. Do not tune it until it passes.** These numbers are criteria, not targets.

## The four gates

- **G1 credentials**: direct text scan; for `.docx/.xlsx/.pptx`, unzip first and scan `word|xl|ppt/*.xml`. A hit on `ghp_` / `github_pat_` / `ghs_` / `sk-` / `AKIA` / `PRIVATE KEY` → `BLOCKED_CREDENTIAL`: that file contributes 0 events, the log only writes `<REDACTED>`, and the snippet, its length and any prefix/suffix are never echoed.
- **G3 staggering**: within one `round`, a single channel gets at most 1 new atom; `round(doc_i,k)=base_i+k*stride`, with `base_i=i mod 5` and `stride=5`. Bulk replay runs on its own `replay` channel and `C_den` is computed separately.
- **G4 E3 accounting**: offline, with no `ARCHIVED` or human-rejection transitions, `R_p^pool` is constantly 1.0 → label it `STUB_BIAS (unavailable offline)` and **never quote it as a conclusion**; only `R_p^conv` may compare channels.
- **G5 baseline lock**: record sha256 before touching any existing file; new requirements go into a separate v-next file, never overwriting a baseline.

## Pitfalls (all of them were hit for real)

1. `pdftotext` without `-layout` flattens the column blocks and destroys every anchor.
2. Whitelist matching such as `WLD-[1-5]` never hits real floats (`WLD` 3.0–5.0).
3. An "anchor ±2 lines" window drops upstream G numbers; use anchor-delimited bands instead.
4. Using a Chinese-language cell as a node boundary crashes: node 07's Chinese cell is empty in the text layer.
5. Traditional-Chinese originals write `生機` and fail against the simplified pattern `生机`. Normalize traditional↔simplified **for matching only**; keep the original characters in any output.
6. Long code pasted into a model chat window gets truncated mid f-string and `ast.parse` fails outright — always deliver in parts.
7. Same-round packing artificially creates complete-graph clogging (`C_den=1.0`). That is a scheduling problem, not a parameter problem.

## How this edition differs from the private master

Mechanism, criteria and readings are **identical**; the only difference is that two labels under copyright protection were desensitized (names recorded as 「汪氏」/「彭氏」, internal ids as `CN_WANG_SHI` / `YIN_PENG_SHI`). Hashes therefore differ from the master. Use the baseline table above; never compare the public edition against master hashes.

## Distribution and license

- What ships is this repo: `SKILL.md` + `scripts/wuxing_sandbox.py`. No corpus text, no private governance docs.
- Code is MIT (see `LICENSE`); this document is CC BY 4.0.
- The sandbox carries a desensitized registry only; it does not grant any rights to the underlying corpus. Clear copyright yourself before quoting source text.

---

# 中文版（原文，与上等价）

## 加载后第一动作（实测模式 vs. 只读审计模式）

回答任何问题前，先检查当前运行环境，强制进入以下两档之一：

1. **实测模式**（具备终端执行权限，且存在 `scripts/wuxing_sandbox.py`）：先执行 `python3 scripts/wuxing_sandbox.py --self-test`，直接给出真实终端输出与算出的 SHA-256 哈希；任一基线值对不上立刻停机。
2. **只读审计模式**（无终端权限，或找不到脚本）：首句必须明确声明*「当前为只读审计模式，未执行本地脚本」*。仅对照用户贴出的日志、读数或报告核查 G1–G5 与 `STUB_BIAS`；**严禁背诵、猜测或伪造基线哈希值与 `PASS` 结论来冒充已运行。**

## 先看这一句（最重要）

本 Skill 的语料是**登记表驱动**（`CORPUS_REGISTRY` 硬编码在 `scripts/wuxing_sandbox.py` 里），**它不解析 PDF、不抽事件**。
它能回答的问题是：*「给定这批已登记语料，动力学结论对不对、可不可复现」*；
它**不能**回答的问题是：*「把这批新文档丢进去会怎样」*。

任何模型加载本 Skill 后，第一件要确认的事是：**手上是登记表还是原件**。若是原件，先补 ingest 层（`pdftotext -layout` → 抽锚点 → 事件），否则会得到一条漂亮的输出而误以为系统通了。

## 安装

把整个目录放进任意支持 SKILL.md 的 agent 的技能目录，例如：

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cp -r memory-flow-dynamics-skill ~/.doubao/skills/memory-flow-dynamics   # 或 .agents/skills/
```

只依赖 Python 3 标准库，无第三方包、无网络请求、无凭证需求。

## 何时用

- 要复核某份「记忆治理 / 语料沙盘」报告里的读数，验证它是不是可复现的。
- 要在本目录跑一次全链路回归（`--self-test`）。
- 要给一批新料做**入口闸门体检**（凭证、乱码、越界写盘）。
- 要判断「同轮集中写入」会不会制造 `clogged`。

## 何时不用

- 需要把新 PDF / 新语料真正入库并生成事件 → 本 Skill 不负责 ingest 层，需自备抽取器。
- 需要「准确率 / 零幻觉」这类承诺 → 本仓库不作此承诺，只承诺同一输入同一结果、可复现、可审计。

## 快速开始

```bash
# 1) 全链路回归（两次必须逐字节一致）
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2) 生成事件流（输出必须落在 simulation/ 内，否则拒跑）
python3 scripts/wuxing_sandbox.py --out simulation/events/wuxing_events.jsonl

# 3) 入口闸门体检（单文件）
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx

# 4) 交错通道 / 回放通道对照
python3 scripts/wuxing_sandbox.py --stagger      # 默认开
python3 scripts/wuxing_sandbox.py --no-stagger   # 强制回放通道
```

## 验收基线（改动后必须逐条对上）

| 项 | 期望值 |
|---|---|
| `--self-test` 两次输出 | 逐字节一致 |
| `scripts/wuxing_sandbox.py` | 41,970 B，sha256 `1f32725b61972d47…` |
| `simulation/events/wuxing_events.jsonl` | 71 行，sha256 `31531e32e003866b…` |
| 交错通道 `C_den` | `per_element` 里 0.5–0.6667，`gold_hist` 只有 `normal: 44`，无 `clogged` |
| 回放通道 `C_den` | 1.0，五条河道各 1 轮 `clogged:1 / normal:16` |
| G1 命中用例 | `BLOCKED_CREDENTIAL`、`admitted_events=0`、输出中令牌串出现 0 次 |

数值对不上就停，不要「调一调让它过」——这些数是判据，不是目标。

## 四道闸门

- **G1 凭证**：文本直扫；`.docx/.xlsx/.pptx` 必须解包后扫 `word|xl|ppt/*.xml`。命中 `ghp_`/`github_pat_`/`ghs_`/`sk-`/`AKIA`/`PRIVATE KEY` → `BLOCKED_CREDENTIAL`，该文件 0 事件入流，日志只写 `<REDACTED>`，**不回显片段、不写长度**。
- **G3 交错**：同一 `round`、单条河道最多写 1 个新原子；`round(doc_i,k)=base_i+k*stride`，`base_i=i mod 5`、`stride=5`。批量回放单开 `replay` 通道，`C_den` 分开统计。
- **G4 E3 口径**：离线无 `ARCHIVED` 与人工驳回流转时，`R_p^pool` 恒 1.0 → 标 `STUB_BIAS (unavailable offline)`，**不得当结论引用**，只用 `R_p^conv` 比较河道。
- **G5 基线锁**：改动既有文件前先记 sha256；新需求一律另开 v-next 文件，不覆盖基线。

## 常见坑（都踩过）

1. `pdftotext` 不加 `-layout` → 列块被压平，锚点全错。
2. `WLD-[1-5]` 这类白名单匹配真实浮点 `WLD`（3.0–5.0）永不命中。
3. 「锚点 ±2 行」取数窗口会漏掉上游 G 编号，必须改成按锚点划分的整带。
4. 中文块当节点边界会崩：节点 07 的中文格在文本层为空。
5. 繁体原件写 `生機`，脚本按简体 `生机` 匹配会失败——繁简归一**只用于匹配**，输出保留原字。
6. 长代码贴进模型对话框会被截断（断在 f-string 中间，`ast.parse` 直接失败）——交付一律分段。
7. 同轮打包会人为制造 `C_den=1.0` 的完全图淤塞，这是排程问题，不是参数问题。

## 这个版本与母版的差异

公开版与私有母版**机制、判据、读数完全一致**，唯一差异是两个受保护期语料的标签做了脱敏（人名记为「汪氏」「彭氏」，内部 id 同步改为 `CN_WANG_SHI` / `YIN_PENG_SHI`）。因此哈希与母版不同，请以本文档的基线表为准，不要拿母版哈希对公开版。

## 分发与许可

- 分发载体即本仓库：`SKILL.md` + `scripts/wuxing_sandbox.py`。不含任何语料原文、不含私有治理文档。
- 代码许可见 `LICENSE`（MIT）；本文档文本 CC BY 4.0。
- 本沙盘只承载脱敏后的登记表，不代表任何语料原文的授权；引用语料请自行处理版权。
