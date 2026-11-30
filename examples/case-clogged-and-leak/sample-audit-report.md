# Sample Audit Report: Clogged Channel & Credential Leak Case
# 审计报告样张：河道淤塞与凭证泄露对照案例

> **Document ID / 报告编号**: `MFD-SAMPLE-2026-001`  
> **Audit Date / 审计日期**: `2026-11-30`  
> **Repository / Commit / 仓库与提交**: `Deepmind-hub777/memory-flow-dynamics-skill` @ `bfd3b65`  
> **Overall Verdict / 总结论**: `PASS (G1 blocked synthetic leak; staggered channel healthy)`

> Filled strictly from CLI output of the commit above. Values that the CLI does not expose are
> marked `n/a`; nothing here is estimated.

---

## [EN] English Version

### 1. Audit Scope & Corpus Registry
* **Audited System / Entity**: `memory-flow-dynamics-skill` public onboarding case (`examples/case-clogged-and-leak/`)
* **Audit Period**: single-point deterministic verification (`2026-11-30`)
* **Execution Mode**: registry-driven sandbox verification (`scripts/wuxing_sandbox.py`) plus a synthetic `.docx` G1 gate test (`make_demo_docs.py` & `run_case.py`).
* **Registered Corpus Summary**:
  * Event stream output: `wuxing_events.jsonl`
  * Total admitted events: `71` lines (the synthetic leaked `.docx` admitted `0` events)

### 2. Hard Gate Verification (G1–G5)
| Gate | Scope | Expected Standard | Observed Result | Verdict |
|---|---|---|---|---|
| **G1 (Credential Gate)** | Unpacked synthetic `.docx` (`word/document.xml`) containing a 24-char dummy `ghp_` token | `BLOCKED_CREDENTIAL`, `admitted_events=0`, `<REDACTED>` only, 0 token echoes | `BLOCKED_CREDENTIAL`, `admitted_events=0`, token string appeared `0` times in stdout and logs | **PASS** |
| **G3 (Staggered Scheduling)** | `--stagger` vs `--no-stagger` comparison | Staggered channel shows no `clogged`; replay isolated | Staggered `normal: 44 / clogged: 0`; replay `clogged: 1 / normal: 16` on each of five channels | **PASS** |
| **G4 (Offline E3 Calibration)** | Offline settling metric (`R_p^pool`) | `R_p^pool = 1.0` flagged as `STUB_BIAS (unavailable offline)` | Each channel reports `rp_pool = STUB_BIAS (unavailable offline)`; excluded from conclusions | **PASS** |
| **G5 (Baseline Lock)** | Public repo core script integrity | `scripts/wuxing_sandbox.py` matches `1f32725b…` | `41,970 B`, SHA-256 `1f32725b…` (exact match) | **PASS** |

### 3. Dual-Channel Readings & Reproducibility Hashes
* **Byte-for-Byte Self-Test (`--self-test` × 2 + `cmp`)**: `IDENTICAL` (exit `0`)
* **Artifact Fingerprints (SHA-256)**:
  * `scripts/wuxing_sandbox.py`: `1f32725b…` (`41,970` B)
  * `wuxing_events.jsonl`: `31531e32…` (`71` lines)
  * `SKILL.md`: `0218f0db02587b76…` (`13,281` B)
* **Channel Dynamics Comparison**:

| Channel Mode | `C_den` (Connectivity Density) | `gold_hist` Distribution | Gate Diagnostics (as exposed by CLI) |
|---|---|---|---|
| **Staggered (`--stagger`)** | `0.5000–0.6667` (≤ 0.70) | `normal: 44` (`clogged: 0`) | `velocity_bounds_pass=True`, `disc_cont_pass=True`, `max_disc_cont_dev=0.0674`, `dual_diagnostic_count=0` |
| **Replay (`--no-stagger`)** | `1.0000` | `clogged: 1 / normal: 16` per channel | `n/a (replay_channel_cden exposes C_den and gold_hist only)` |

### 4. Anomalies & `STUB_BIAS` Disclosure
* **Offline `STUB_BIAS` Disclosure**: `R_p^pool` evaluates to `1.0` offline and is explicitly marked `STUB_BIAS (unavailable offline)`; it is not cited as a performance conclusion.
* **Observed Anomalies / Blocked Files**:
  * The synthetic `.docx` produced by `make_demo_docs.py` triggered G1 (`BLOCKED_CREDENTIAL`, `<REDACTED>`). No credential fragment or length leaked into logs.
  * Batch replay (`--no-stagger`) reproduced artificial complete-graph clogging (`C_den = 1.0`), confirming the effect is scheduling-induced rather than parameter-induced.

### 5. Disclaimer & Liability Boundary
1. **Core Commitment**: This sample demonstrates **same input = same output, reproducibility, and auditability** on public commit `bfd3b65`. It makes **NO promise of model accuracy or zero hallucination**.
2. **Scope Covered**: deterministic sandbox outputs, SHA-256 verification, and G1/G3/G4/G5 gate behavior on the registered demonstration case.
3. **Scope NOT Covered**: production raw-document ingestion, model semantic truthfulness, or external runtime security.
4. **Liability**: provided strictly as an open-source reference sample; no commercial warranty is implied.

### 6. Dual Sign-Off
| Role | Name & Title | Organization | Signature | Date |
|---|---|---|---|---|
| **Auditor / 审计方** | `[Sample / Reference Run]` | `memory-flow-dynamics-skill` | `—` | `2026-11-30` |
| **Commissioning Party / 委托方** | `[Public Verification]` | `Open-Source Community` | `—` | `2026-11-30` |

---

## [ZH] 中文镜像版

### 1. 审计范围与语料登记表
* **受审系统 / 机构**：`memory-flow-dynamics-skill` 公开仓十分钟演示案例（`examples/case-clogged-and-leak/`）
* **审计周期**：单点确定性复核（`2026-11-30`）
* **执行口径**：登记表驱动沙盘复核（`scripts/wuxing_sandbox.py`）+ 合成 `.docx` G1 凭证闸门测试（`make_demo_docs.py` 与 `run_case.py`）。
* **语料登记摘要**：
  * 事件流输出：`wuxing_events.jsonl`
  * 入流事件总数：`71` 行（含假令牌的合成 `.docx` 入流 `0` 事件）

### 2. 四道硬闸门实测结果（G1–G5）
| 闸门 | 核查范围 | 验收标准 | 实测结果 | 判定 |
|---|---|---|---|---|
| **G1（凭证闸门）** | 含 24 位假 `ghp_` 令牌的合成 `.docx`（`word/document.xml`） | `BLOCKED_CREDENTIAL`、`admitted_events=0`、仅记 `<REDACTED>`（令牌回显 0 次） | `BLOCKED_CREDENTIAL`、`admitted_events=0`，输出与日志中令牌串出现 `0` 次 | **PASS** |
| **G3（交错排程）** | `--stagger` 与 `--no-stagger` 对照 | 交错通道无 `clogged`；回放通道独立统计 | 交错通道 `normal: 44 / clogged: 0`；回放通道五河道各 `clogged: 1 / normal: 16` | **PASS** |
| **G4（离线口径）** | 离线沉淀指标（`R_p^pool`） | 离线 `R_p^pool = 1.0` 标 `STUB_BIAS (unavailable offline)` | 各河道 `rp_pool = STUB_BIAS (unavailable offline)`，未作结论引用 | **PASS** |
| **G5（基线锁）** | 公开仓核心脚本完整性 | `scripts/wuxing_sandbox.py` 对齐 `1f32725b…` | `41,970 B`，SHA-256 `1f32725b…`（完全一致） | **PASS** |

### 3. 双通道读数与可复现哈希凭证
* **逐字节自检（`--self-test` × 2 + `cmp`）**：`IDENTICAL`（退出码 `0`）
* **关键产物指纹（SHA-256）**：
  * `scripts/wuxing_sandbox.py`：`1f32725b…`（`41,970` B）
  * `wuxing_events.jsonl`：`31531e32…`（`71` 行）
  * `SKILL.md`：`0218f0db02587b76…`（`13,281` B）
* **双通道动力学对照**：

| 通道模式 | `C_den`（连通密度） | `gold_hist` 状态分布 | 闸门诊断项（按 CLI 实际输出） |
|---|---|---|---|
| **交错通道（`--stagger`）** | `0.5000–0.6667`（≤ 0.70） | `normal: 44`（`clogged: 0`） | `velocity_bounds_pass=True`、`disc_cont_pass=True`、`max_disc_cont_dev=0.0674`、`dual_diagnostic_count=0` |
| **回放通道（`--no-stagger`）** | `1.0000` | 五河道各 `clogged: 1 / normal: 16` | `n/a（replay_channel_cden 只暴露 C_den 与 gold_hist）` |

### 4. 异常项与 `STUB_BIAS` 披露
* **离线 `STUB_BIAS` 披露**：离线环境下 `R_p^pool` 恒等于 `1.0`，已明确标注为 `STUB_BIAS (unavailable offline)`，不作为性能结论引用。
* **实测异常 / 拦截记录**：
  * `make_demo_docs.py` 现场生成的合成 `.docx` 触发 G1 拦截（`BLOCKED_CREDENTIAL`、`<REDACTED>`），日志未泄露任何片段或长度。
  * 批量回放（`--no-stagger`）复现了 `C_den = 1.0` 的完全图淤塞，验证该现象源于同轮打包排程，而非模型参数。

### 5. 免责边界与责任归属
1. **核心承诺**：本样张仅证明公开仓提交 `bfd3b65` 下的**「同一输入同一结果、可复现、可审计」**，**不对模型准确率或零幻觉作任何承诺**。
2. **覆盖范围**：演示案例下的确定性沙盘输出、SHA-256 核验及 G1/G3/G4/G5 闸门行为。
3. **不覆盖范围**：生产环境原始文档抽取、模型语义真实性及外部运行环境安全。
4. **责任归属**：仅作开源参考样张，不构成商业担保。

### 6. 双方签署位
（见上方双语签署表 / Refer to the Dual Sign-Off table above）
