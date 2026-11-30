# Memory Flow Governance Audit Report (Template)
# 记忆流治理审计报告（空白母版）

> **Document ID / 报告编号**: `{{AUDIT_ID}}`  
> **Audit Date / 审计日期**: `{{YYYY-MM-DD}}`  
> **Repository / Commit / 仓库与提交**: `{{REPO_URL}}` @ `{{COMMIT_SHA}}`  
> **Overall Verdict / 总结论**: `{{PASS / FAIL / CONDITIONAL_PASS}}`

> **Filling rule / 填表纪律**: only observed readings. If the CLI does not expose a value, write
> `n/a (not exposed by CLI output)` — never estimate, never infer. A number that does not match
> the baseline means the audit FAILS; it is not a prompt to retune parameters.
> 只填实测读数；命令行不输出的项写 `n/a (not exposed by CLI output)`，不估、不推。
> 数字与基线不一致即判 FAIL，不是"调参数让它过"的信号。

---

## [EN] English Version

### 1. Audit Scope & Corpus Registry
* **Audited System / Entity**: `{{CLIENT_OR_SYSTEM_NAME}}`
* **Audit Period**: `{{START_DATE}}` to `{{END_DATE}}`
* **Execution Mode**: Registry-driven sandbox verification (`scripts/wuxing_sandbox.py`). *Note: this audit verifies reproducibility and gate compliance on registered corpus entries; it does not parse raw PDFs or documents.*
* **Registered Corpus Summary**:
  * Total registered entries: `{{ENTRY_COUNT}}`
  * Event stream output path: `{{EVENT_STREAM_PATH}}`
  * Total admitted events: `{{EVENT_COUNT}}`

### 2. Hard Gate Verification (G1–G5)
| Gate | Scope | Expected Standard | Observed Result | Verdict |
|---|---|---|---|---|
| **G1 (Credential Gate)** | Plaintext files and unpacked `.docx/.xlsx/.pptx` XML | Block `ghp_`/`github_pat_`/`ghs_`/`sk-`/`AKIA`/`PRIVATE KEY`; `admitted_events=0`; log `<REDACTED>` only (no fragment, no length, no prefix/suffix) | `{{G1_OBSERVED}}` | `{{PASS/FAIL}}` |
| **G3 (Staggered Scheduling)** | Channel write cadence | At most 1 new atom per channel per round (`base_i = i mod 5, stride = 5`); batch replay isolated in its own `replay` channel | `{{G3_OBSERVED}}` | `{{PASS/FAIL}}` |
| **G4 (Offline E3 Calibration)** | Settling metric (`R_p^pool`) | Mark offline `R_p^pool = 1.0` as `STUB_BIAS (unavailable offline)`; compare channels with `R_p^conv` only | `{{G4_OBSERVED}}` | `{{PASS/FAIL}}` |
| **G5 (Baseline Lock)** | Core script and spec integrity | SHA-256 of locked baseline files unchanged | `{{G5_OBSERVED}}` | `{{PASS/FAIL}}` |

### 3. Dual-Channel Readings & Reproducibility Hashes
* **Byte-for-Byte Self-Test (`--self-test` × 2 + `cmp`)**: `{{IDENTICAL / MISMATCH}}`
* **Artifact Fingerprints (SHA-256)**:
  * `scripts/wuxing_sandbox.py`: `{{SANDBOX_SHA256}}` (`{{SANDBOX_BYTES}}` B)
  * `wuxing_events.jsonl`: `{{EVENTS_SHA256}}` (`{{EVENTS_LINES}}` lines)
  * `SKILL.md`: `{{SKILL_SHA256}}` (`{{SKILL_BYTES}}` B)
* **Channel Dynamics Comparison**:

| Channel Mode | `C_den` (Connectivity Density) | `gold_hist` Distribution | Gate Diagnostics (as exposed by CLI) |
|---|---|---|---|
| **Staggered (`--stagger`)** | `{{STAGGER_CDEN}}` | `{{STAGGER_GOLD_HIST}}` | `{{STAGGER_DIAGNOSTICS}}` |
| **Replay (`--no-stagger`)** | `{{REPLAY_CDEN}}` | `{{REPLAY_GOLD_HIST}}` | `{{REPLAY_DIAGNOSTICS}}` |

> Diagnostics available in the staggered channel output: `velocity_bounds_pass`,
> `disc_cont_pass`, `max_disc_cont_dev`, `dual_diagnostic_count`.
> The replay channel is summarized by `replay_channel_cden`, which exposes only `C_den` and
> `gold_hist` — record that as `n/a` rather than inventing a value.

### 4. Anomalies & `STUB_BIAS` Disclosure
* **Offline `STUB_BIAS` Disclosure**: Offline sandbox runs have no live `ARCHIVED` transitions and no human rejection loop, so `R_p^pool` stays at `1.0` and is marked `STUB_BIAS (unavailable offline)`. It is **excluded** from all conclusions; channel settling is judged by `R_p^conv` only.
* **Observed Anomalies / Blocked Files**:
  * `{{ANOMALY_OR_NONE}}`

### 5. Disclaimer & Liability Boundary
1. **Core Commitment**: This audit guarantees **same input = same output, reproducibility, and auditability** under the specified commit and gate rules. It makes **NO promise of model accuracy, truthfulness, or zero hallucination**.
2. **What This Report Covers**:
   * Deterministic reproducibility of sandbox outputs and SHA-256 verification.
   * Compliance with G1 credential blocking, G3 channel-scheduling separation, G4 offline-bias disclosure, and G5 baseline integrity.
3. **What This Report Does NOT Cover**:
   * Upstream raw-document ingestion, OCR/PDF extraction accuracy, or semantic correctness of underlying model generations.
   * Legal compliance, copyright clearance, or runtime security outside the audited repository state.
4. **Allocation of Liability**: The auditor is responsible solely for faithfully executing and truthfully reporting the deterministic checks in Sections 2–3 against the frozen commit SHA. All downstream deployment decisions, model outputs, and operational risks remain the sole responsibility of the commissioning party.

### 6. Dual Sign-Off
| Role | Name & Title | Organization | Signature | Date |
|---|---|---|---|---|
| **Auditor / 审计方** | `{{AUDITOR_NAME}}` | `{{AUDITOR_ORG}}` | `________________` | `{{YYYY-MM-DD}}` |
| **Commissioning Party / 委托方** | `{{CLIENT_NAME}}` | `{{CLIENT_ORG}}` | `________________` | `{{YYYY-MM-DD}}` |

---

## [ZH] 中文镜像版

### 1. 审计范围与语料登记表
* **受审系统 / 机构**：`{{CLIENT_OR_SYSTEM_NAME}}`
* **审计周期**：`{{START_DATE}}` 至 `{{END_DATE}}`
* **执行口径**：登记表驱动的沙盘复核（`scripts/wuxing_sandbox.py`）。*注：本审计仅验证已登记语料的可复现性与闸门合规性，不执行原始 PDF/文档解析。*
* **语料登记摘要**：
  * 登记条目总数：`{{ENTRY_COUNT}}`
  * 事件流输出路径：`{{EVENT_STREAM_PATH}}`
  * 入流事件总数：`{{EVENT_COUNT}}`

### 2. 四道硬闸门实测结果（G1–G5）
| 闸门 | 核查范围 | 验收标准 | 实测结果 | 判定 |
|---|---|---|---|---|
| **G1（凭证闸门）** | 纯文本及解包后的 `.docx/.xlsx/.pptx` XML | 拦截 `ghp_`/`github_pat_`/`ghs_`/`sk-`/`AKIA`/`PRIVATE KEY`；`admitted_events=0`；日志仅写 `<REDACTED>`（不回显片段、长度、前后缀） | `{{G1_OBSERVED}}` | `{{PASS/FAIL}}` |
| **G3（交错排程）** | 河道写入节律 | 同 `round` 单河道最多写 1 个新原子（`base_i = i mod 5, stride = 5`）；批量回放单开 `replay` 通道统计 | `{{G3_OBSERVED}}` | `{{PASS/FAIL}}` |
| **G4（离线口径）** | 沉淀指标（`R_p^pool`） | 离线 `R_p^pool = 1.0` 强制标 `STUB_BIAS (unavailable offline)`，不得当结论引用；仅用 `R_p^conv` 比较 | `{{G4_OBSERVED}}` | `{{PASS/FAIL}}` |
| **G5（基线锁）** | 核心脚本与规范完整性 | 锁定基线文件的 SHA-256 未发生任何变动 | `{{G5_OBSERVED}}` | `{{PASS/FAIL}}` |

### 3. 双通道读数与可复现哈希凭证
* **逐字节自检（`--self-test` × 2 + `cmp`）**：`{{IDENTICAL / MISMATCH}}`
* **关键产物指纹（SHA-256）**：
  * `scripts/wuxing_sandbox.py`：`{{SANDBOX_SHA256}}`（`{{SANDBOX_BYTES}}` B）
  * `wuxing_events.jsonl`：`{{EVENTS_SHA256}}`（`{{EVENTS_LINES}}` 行）
  * `SKILL.md`：`{{SKILL_SHA256}}`（`{{SKILL_BYTES}}` B）
* **双通道动力学对照**：

| 通道模式 | `C_den`（连通密度） | `gold_hist` 状态分布 | 闸门诊断项（按 CLI 实际输出） |
|---|---|---|---|
| **交错通道（`--stagger`）** | `{{STAGGER_CDEN}}` | `{{STAGGER_GOLD_HIST}}` | `{{STAGGER_DIAGNOSTICS}}` |
| **回放通道（`--no-stagger`）** | `{{REPLAY_CDEN}}` | `{{REPLAY_GOLD_HIST}}` | `{{REPLAY_DIAGNOSTICS}}` |

> 交错通道输出中可用的诊断项：`velocity_bounds_pass`、`disc_cont_pass`、`max_disc_cont_dev`、`dual_diagnostic_count`。
> 回放通道由 `replay_channel_cden` 汇总，只暴露 `C_den` 与 `gold_hist`——这一格写 `n/a`，不要编数。

### 4. 异常项与 `STUB_BIAS` 披露
* **离线 `STUB_BIAS` 披露**：离线沙盘没有在线 `ARCHIVED` 冷归档与人工驳回流转，`R_p^pool` 恒等于 `1.0`（标为 `STUB_BIAS (unavailable offline)`），**不作为审计结论依据**；河道沉淀转化仅以 `R_p^conv` 为准。
* **实测异常 / 拦截记录**：
  * `{{ANOMALY_OR_NONE}}`

### 5. 免责边界与责任归属
1. **核心承诺**：本报告仅承诺在指定代码提交与闸门规则下**「同一输入同一结果、可复现、可审计」**，**绝不对模型准确率、事实正确性或零幻觉作任何背书**。
2. **本报告覆盖范围**：
   * 沙盘输出的逐字节确定性复现与 SHA-256 哈希核验。
   * G1 凭证拦截、G3 通道排程隔离、G4 离线偏置披露及 G5 基线锁定的合规状态。
3. **本报告不覆盖范围**：
   * 上游原始文档入库、OCR/PDF 抽取精度，以及底层模型生成内容的语义正确性。
   * 受审提交状态之外的法律合规、语料版权归属及线上运行环境安全。
4. **责任归属**：审计方仅对第 2–3 节所列确定性检查在冻结提交（Commit SHA）下的如实执行与报告负责；所有下游部署决策、模型实际输出及业务运营风险均由委托方自行承担。

### 6. 双方签署位
（见上方双语签署表 / Refer to the Dual Sign-Off table above）
