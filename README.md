# memory-flow-dynamics-skill

A **memory-flow dynamics sandbox** that any agent supporting `SKILL.md` can load directly. It checks whether the readings in a corpus-governance report are actually reproducible, and it enforces a credential gate on the way in.

> English first; the Chinese version follows below and is equivalent.

## What it is

It splits an **already-registered** corpus into five channels along the wuxing (five-phase) graph (5 generating + 5 restraining edges), runs 30 simulation rounds, and reports: flow-velocity overruns, clogging (`clogged`), discrete-vs-continuous deviation, connectivity, and the G1 credential scan.

Same input, same output. Two `--self-test` runs are byte-identical, and results match across machines (Windows / Linux).

## What it is not

- **It never parses PDFs.** The corpus is a hardcoded registry inside the script; it does not read source files or extract events. Feed it a fresh document and you will get a handsome output while wrongly believing the pipeline works — that is the worst failure mode.
- **It makes no "accuracy / zero-hallucination" claim.** It promises exactly three things: same input → same output, reproducible, auditable.
- It contains no corpus text. In this public edition, two personal-name labels are desensitized (「汪氏」/「彭氏」, internal ids `CN_WANG_SHI` / `YIN_PENG_SHI`).

## Install

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cp -r memory-flow-dynamics-skill ~/.agents/skills/memory-flow-dynamics
```

Put it into the skill directory of the agent you use (`SKILL.md` and `scripts/` side by side). Python 3 standard library only — no dependencies, no network calls.

## Run

```bash
python3 scripts/wuxing_sandbox.py --self-test          # regression; two runs must match
python3 scripts/wuxing_sandbox.py --out simulation/events/wuxing_events.jsonl
python3 scripts/wuxing_sandbox.py --scan-file some.docx  # G1 credential gate
python3 scripts/wuxing_sandbox.py --no-stagger           # replay-channel comparison
```

Baselines are in the "Acceptance baseline" table of `SKILL.md`. If a number does not match, stop — do not tune it until it passes.

## Use it as a CI gate (5 lines)

```yaml
- name: Memory Flow Governance Gate
  uses: Deepmind-hub777/memory-flow-dynamics-skill@main
  with:
    run_self_test: "true"
    scan_files: "docs/report.docx notes/handoff.md"
```

What it actually does, and one thing worth knowing: the sandbox is a **reporting tool**, so it exits `0` even when it finds a credential. The gate step parses the `g1_scans` statuses and **turns `BLOCKED_CREDENTIAL` into a red build** — otherwise the whole gate would be decoration. It also enforces the G5 baseline hash (`1f32725b…`) and runs `--self-test` twice with `cmp`.

## Ten-minute demo

`examples/case-clogged-and-leak/` reproduces, in one command, both a clogged channel and a leaked credential, and asserts the published baseline hashes. See its own README.

## License

Code is MIT (see `LICENSE`); documentation is CC BY 4.0.

---

# 中文版

一个可被任意支持 SKILL.md 的模型直接加载的「记忆流动力学沙盘」。用来核查语料治理报告里的读数是不是可复现的，并强制过凭证闸门。

## 它是什么

把一批**已登记**的语料按五行分成五条河道（相生 / 相克各 5 条边），跑 30 轮模拟，输出：流速越界、淤塞（`clogged`）、离散-连续偏差、连通度、以及 G1 凭证扫描结果。

同一输入，同一输出。两次 `--self-test` 逐字节一致；跨机器（Windows / Linux）结果一致。

## 它不是什么

- **不解析 PDF**：语料是脚本里的硬编码登记表，不读原件、不抽事件。拿新文档直接喂它，会得到一条漂亮的输出而误以为系统通了——这是最坏失败。
- **不作「准确率 / 零幻觉」承诺**。只承诺：同一输入同一结果、可复现、可审计。
- 不含任何语料原文。公开版把人名标签脱敏为「汪氏」「彭氏」，内部 id 为 `CN_WANG_SHI` / `YIN_PENG_SHI`。

## 装法

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cp -r memory-flow-dynamics-skill ~/.agents/skills/memory-flow-dynamics
```

放进你所用 agent 的技能目录（`SKILL.md` 与 `scripts/` 同级即可）。纯 Python 3 标准库，无依赖、无网络请求。

## 跑法

```bash
python3 scripts/wuxing_sandbox.py --self-test          # 回归，两次必须一致
python3 scripts/wuxing_sandbox.py --out simulation/events/wuxing_events.jsonl
python3 scripts/wuxing_sandbox.py --scan-file some.docx  # G1 凭证闸门体检
python3 scripts/wuxing_sandbox.py --no-stagger           # 回放通道对照
```

验收基线见 `SKILL.md` 的「验收基线」表。数值对不上就停，不要调数让它过。

## 接进 CI（5 行）

```yaml
- name: Memory Flow Governance Gate
  uses: Deepmind-hub777/memory-flow-dynamics-skill@main
  with:
    run_self_test: "true"
    scan_files: "docs/report.docx notes/handoff.md"
```

它实际做什么、以及一件值得知道的事：沙盘是**报告型工具**，命中凭证时也返回退出码 `0`。所以门禁步骤会解析 `g1_scans` 里的状态，把 `BLOCKED_CREDENTIAL` **转成红灯构建**——否则整套门禁只是装饰。它同时锁 G5 基线哈希（`1f32725b…`），并跑两次 `--self-test` 做 `cmp`。

## 十分钟演示

`examples/case-clogged-and-leak/`，一条命令同时复现「河道淤塞」与「明文密钥泄漏」，并当天断言公开仓基线哈希。详见该目录自己的 README。

## 许可

代码 MIT（见 `LICENSE`），文档 CC BY 4.0。
