# memory-flow-dynamics-skill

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

## 许可

代码 MIT（见 `LICENSE`），文档 CC BY 4.0。
