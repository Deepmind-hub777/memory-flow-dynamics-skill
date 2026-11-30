[English](README.md) | [简体中文](README.zh-CN.md) | [ภาษาไทย](README.th.md) | [العربية](README.ar.md) | [فارسی](README.fa.md) | [Español](README.es.md)

# memory-flow-dynamics · 记忆河道质检仪

**面向 AI Agent 的确定性记忆治理沙盘与入仓闸门。**
验证记忆流读数可复现、排查河道淤塞、拦截明文凭证泄露——纯 Python 3 标准库，零第三方依赖。

> **先看这两句（最重要）**
>
> 1. **登记表驱动**：本工具审计已登记的语料表（`scripts/wuxing_sandbox.py`），**不解析原始 PDF**，也不从任意文档自动抽取事件。
> 2. **硬边界声明**：我们只承诺**「同一输入同一结果、可复现、可审计」**，**绝不承诺模型准确率或零幻觉**。

---

## 10 分钟快速上手

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cd memory-flow-dynamics-skill

# 1. 两次自检逐字节比对
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2. 运行 10 分钟对比案例（同轮淤塞 vs. 交错通道 + 合成 .docx 假令牌拦截）
python3 examples/case-clogged-and-leak/run_case.py

# 3. 单文件 G1 凭证闸门体检
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx
```

## 公开仓验收基线（对不上就停机，禁止调参凑数）

| 核验项 | 期望基线 |
|---|---|
| `--self-test` 连跑两次（`cmp`） | 逐字节 `IDENTICAL` |
| `scripts/wuxing_sandbox.py` | 41,970 B，SHA-256 `1f32725b…` |
| `simulation/events/wuxing_events.jsonl`（由 `--out` 生成） | 71 行，SHA-256 `31531e32…` |
| 交错通道（`--stagger`） | `C_den` 0.5000–0.6667，`gold_hist`：`normal: 44`，`clogged: 0` |
| 回放通道（`--no-stagger`） | `C_den` 1.0，五条河道各 `clogged: 1` / `normal: 16` |
| G1 凭证命中 | `BLOCKED_CREDENTIAL`、`admitted_events=0`、日志仅写 `<REDACTED>`（令牌回显 0 次） |

## 四道硬闸门（G1–G5）

- **G1（凭证闸门）**：文本直扫，`.docx/.xlsx/.pptx` 解包扫描 `word|xl|ppt/*.xml`。命中 `ghp_`、`github_pat_`、`ghs_`、`sk-`、`AKIA`、`PRIVATE KEY` 一律阻断（`admitted_events=0`），日志只记 `<REDACTED>`，不回显片段与长度。
- **G3（交错排程）**：同 round 单河道最多写 1 个新原子（`base_i = i mod 5`，`stride = 5`）；批量回放单开 replay 通道分开统计。
- **G4（离线口径）**：离线环境下 `R_p^pool = 1.0` 强制标 `STUB_BIAS (unavailable offline)`，禁止作结论引用，只用 `R_p^conv` 比较沉淀。
- **G5（基线锁）**：锁定核心脚本与规范的 SHA-256 指纹；新需求一律另开文件。

## CI 接入与审计模板

- **GitHub Action**：在工作流中加入 `uses: Deepmind-hub777/memory-flow-dynamics-skill@main`，每次 PR 自动跑 G1、G5 与 `--self-test`。
- **审计报告**：空白母版见 `templates/audit-report-template.md`，真实读数样张见 `examples/case-clogged-and-leak/sample-audit-report.md`。
- **Agent Skill**：将 `SKILL.md` 直接挂载至 Claude、Gemini、Codex 或豆包工作流即可启用。

## 许可

代码 MIT，文档 CC BY 4.0，见 `LICENSE`。
