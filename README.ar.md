[English](README.md) | [简体中文](README.zh-CN.md) | [ภาษาไทย](README.th.md) | [العربية](README.ar.md) | [فارسی](README.fa.md) | [Español](README.es.md)

# memory-flow-dynamics · فاحص قنوات الذاكرة

**أداة فحص حتمية لحوكمة ذاكرة وكلاء الذكاء الاصطناعي (AI Agents).**
تحقّق من قابلية التكرار، اكشف انسداد قنوات الذاكرة، وافرض بوابات صارمة لمنع تسرّب المفاتيح السرية — بمكتبة Python 3 القياسية فقط ودون أي تبعيات خارجية.

> **اقرأ هاتين القاعدتين أولاً**
>
> 1. **تعتمد على سجلّ النصوص فقط**: تفحص الأداة المدخلات المسجّلة في `scripts/wuxing_sandbox.py`، و**لا تحلّل ملفات PDF الخام** ولا تستخرج أحداثاً من مستندات عشوائية.
> 2. **حدود الالتزام الصارمة**: نضمن **نفس المدخلات = نفس المخرجات، وقابلية التكرار، وقابلية التدقيق**. **لا نعد بدقة النموذج أو انعدام الهلوسة**.

---

## البدء السريع (التحقق خلال 10 دقائق)

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cd memory-flow-dynamics-skill

# 1. التحقق الحتمي بايت ببايت
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2. تشغيل حالة الاختبار السريع (انسداد القناة + ملف .docx يحتوي على رمز تجريبي)
python3 examples/case-clogged-and-leak/run_case.py

# 3. فحص ملف واحد عبر بوابة المفاتيح السرية G1
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx
```

## خط الأساس العام (توقّف فوراً عند أي اختلاف)

| بند الفحص | خط الأساس المطلوب |
|---|---|
| تشغيل `--self-test` مرتين (`cmp`) | تطابق تام بايت ببايت (`IDENTICAL`) |
| `scripts/wuxing_sandbox.py` | الحجم 41,970 B، بصمة SHA-256 تبدأ بـ `1f32725b…` |
| `simulation/events/wuxing_events.jsonl` (يُولَّد بواسطة `--out`) | 71 سطراً، بصمة SHA-256 تبدأ بـ `31531e32…` |
| القناة المتداخلة (`--stagger`) | قيمة `C_den` بين 0.5000–0.6667، و`gold_hist`: `normal: 44` و`clogged: 0` |
| قناة الإعادة (`--no-stagger`) | قيمة `C_den` تساوي 1.0، ولكل قناة `clogged: 1` / `normal: 16` |
| رصد مفتاح سري في G1 | `BLOCKED_CREDENTIAL`، و`admitted_events=0`، و`<REDACTED>` فقط (صفر طباعة للرمز) |

## البوابات الأربع الصارمة (G1–G5)

- **بوابة G1 (المفاتيح السرية)**: تفحص النصوص المباشرة وتفك ضغط `.docx/.xlsx/.pptx` لفحص `word|xl|ppt/*.xml`. تمنع فوراً `ghp_` و`github_pat_` و`ghs_` و`sk-` و`AKIA` و`PRIVATE KEY` مع `admitted_events=0` وتسجّل `<REDACTED>` فقط.
- **بوابة G3 (الجدولة المتداخلة)**: تحصر الكتابة بذرة جديدة واحدة كحد أقصى لكل قناة في كل جولة (`base_i = i mod 5`, `stride = 5`)، وتعزل الإعادة الجماعية في قناة replay مستقلة.
- **بوابة G4 (معايرة الوضع غير المتصل)**: تضع وسم `STUB_BIAS (unavailable offline)` على `R_p^pool = 1.0` وتمنع الاستشهاد به، وتعتمد `R_p^conv` فقط للمقارنة.
- **بوابة G5 (قفل خط الأساس)**: تقفل بصمات SHA-256 للملفات الأساسية؛ أي ميزة جديدة تُضاف في ملفات منفصلة.

## التكامل مع CI وقالب تقرير التدقيق

- **GitHub Action**: أضف `uses: Deepmind-hub777/memory-flow-dynamics-skill@main` لتفعيل G1 وG5 و`--self-test` تلقائياً في كل PR.
- **تقرير التدقيق**: استخدم القالب في `templates/audit-report-template.md` (ونموذج التطبيق في `examples/case-clogged-and-leak/sample-audit-report.md`).
- **مهارة الوكيل (Skill)**: حمّل ملف `SKILL.md` مباشرة في بيئات Claude أو Gemini أو Codex أو Doubao.

## الترخيص

الشيفرة MIT والوثائق CC BY 4.0. راجع `LICENSE`.
