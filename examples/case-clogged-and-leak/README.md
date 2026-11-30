# Ten-minute case: clogging is made by scheduling, the leaked key enters at the door

> English first; Chinese follows below.

One command reproduces two failures at once: **a clogged memory channel** and **a plaintext credential reaching the ingest layer**. Every number is asserted against the published baseline — if it does not match, you stop; you do not tune parameters until it looks right.

## Run it

From the repository root (Python 3.9+, no third-party dependencies):

```bash
python3 examples/case-clogged-and-leak/run_case.py
```

You get three blocks and a final `PASS` / `FAIL`. Everything is built in a temporary directory and deleted afterwards; nothing is written into the repo.

## What it demonstrates

**Block 1 — baseline reproduction.** Default staggered scheduling produces the event stream; the run asserts **71 lines** and sha256 `31531e32e003866b02f5779842111bc857c536c9db9b6dd5d4e833476cddae1b`, the baseline stated in this public repo. (Note: the public sanitized script is `1f32725b…`; the private master hash will never match here.)

**Block 2 — clogging comparison.** Same corpus, only the scheduling mode changes:

| Channel | Stagger `C_den` | Replay `C_den` | Stagger `gold_hist` | Replay `gold_hist` |
|---|---|---|---|---|
| WOOD | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| FIRE | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| EARTH | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| METAL | 0.5000 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| WATER | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |

`C_den` approaching 1.0 means every node in that channel is connected to every other node: connectivity stops discriminating. **The conclusion: not a single document changed, only the write rhythm — and all five channels jam.** So when you see `C_den=1.0`, suspect the scheduler before suspecting the corpus. That is exactly what gate G3 exists to prevent.

**Block 3 — G1 interception.** Two `.docx` files are generated on the fly: a clean note, and one carrying a 24-character fake token. `--scan-file` returns `CLEAN` for the first; for the second, `BLOCKED_CREDENTIAL`, `admitted_events=0`, detail `<REDACTED>`, and the token never appears anywhere in the output.

## Why the token is 24 characters, assembled at runtime

Three constraints must hold simultaneously:

- **Long enough for the local gate**: the pattern requires `ghp_[A-Za-z0-9]{20,}`, so 24 characters always hits.
- **Short enough for GitHub not to care**: Push Protection recognizes the 36-character real-token shape, so 24 characters does not trigger it and the demo can be committed normally.
- **No literal in the source**: the prefix is assembled from single characters and the suffix comes from a fixed seed, so no matchable string exists in the repo.

## What this case does not prove

It proves exactly three things: **the entry gate blocks, scheduling can create or avoid clogging, and the same input yields the same output.** It proves nothing about the accuracy of any content, and makes no "no hallucination" claim. The repo only promises reproducible and auditable.

## Add your own step

Swap the `--scan-file` arguments in `run_case.py` for your real `.docx/.xlsx/.pptx` files to health-check a batch of material. Hits are blocked without echoing the secret, so this is safe to run in CI.

---

# 中文版

这个目录干一件事：**用两分钟真跑一遍，把「记忆淤塞」和「明文密钥入库」同时演出来**，
而且跑出来的数必须和公开仓基线逐字节对上——对不上就是有问题，不要调参数凑。

## 怎么跑

在仓库根目录执行（只需要 Python 3.9+，零第三方依赖）：

```bash
python3 examples/case-clogged-and-leak/run_case.py
```

跑完你会看到三段输出，最后一行是 `PASS` 或 `FAIL`。全部产物落在临时目录，跑完即弃，
不会在仓库里留下任何文件。

## 它演示了什么

**第一段：基线复现。** 用默认的交错排程生成事件流，断言 **71 行**、sha256
`31531e32e003866b02f5779842111bc857c536c9db9b6dd5d4e833476cddae1b`。
这个哈希是公开版仓库文档里写的基线（注意：公开版与私有母版的脚本哈希不同，
公开版是 `1f32725b…`，对母版哈希一定对不上）。

**第二段：淤塞对照。** 同一批语料，只把排程从交错切成批量回放：

| 河道 | 交错 `C_den` | 回放 `C_den` | 交错 `gold_hist` | 回放 `gold_hist` |
|---|---|---|---|---|
| WOOD | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| FIRE | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| EARTH | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| METAL | 0.5000 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |
| WATER | 0.6667 | 1.0000 | `normal: 44` | `clogged: 1, normal: 16` |

`C_den` 逼近 1.0 的含义是：这条河道里每个节点都和所有节点连上了，连通度失去分辨力。
**关键结论：语料一条没改，只改写入节奏，五条河道全堵死。** 所以看到 `C_den=1.0`，
先怀疑排程，不要先怀疑语料——这正是 G3 那条硬规则要防的事。

**第三段：G1 拦截。** 现场生成两份 `.docx`：一份干净笔记，一份埋了 24 位假令牌。
跑 `--scan-file` 得到：干净件 `CLEAN` 放行；埋令牌件 `BLOCKED_CREDENTIAL`、
`admitted_events=0`、日志只写 `<REDACTED>`，令牌串不出现在任何输出里。

## 为什么令牌是 24 位、而且是现场拼的

三个约束同时满足才算干净：

- **够长，本地 G1 必须拦**：本仓闸门正则要求 `ghp_[A-Za-z0-9]{20,}`，24 位必命中。
- **不够长，GitHub 不认**：Push Protection 认的是 36 位的真令牌形态，24 位不触发，
  所以这个演示包可以正常提交进仓库，不会被推不上去。
- **源码里没有字面量**：前缀拆成单字符拼接、后缀用固定种子生成，仓库里搜不到可匹配的串。

## 这个案例不能证明什么

它只证明三件事成立：**入口闸门拦得住、排程能造出/避开淤塞、同一输入同一输出可复现**。
它**不证明**任何内容的准确性，也不证明「不会幻觉」——本仓对外只承诺可复现、可审计。

## 想自己加一步

把 `run_case.py` 里的 `--scan-file` 换成你手上真实的 `.docx/.xlsx/.pptx`，
就能直接给一批料做入口体检。命中会拦、不会打印令牌片段，可以放心在 CI 里跑。
