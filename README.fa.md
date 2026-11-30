[English](README.md) | [简体中文](README.zh-CN.md) | [ภาษาไทย](README.th.md) | [العربية](README.ar.md) | [فارسی](README.fa.md) | [Español](README.es.md)

# memory-flow-dynamics · بازرس کانال‌های حافظه

**ابزار بازرسی قطعی برای حاکمیت حافظه در عامل‌های هوش مصنوعی (AI Agents).**
تکرارپذیری خروجی را راستی‌آزمایی کنید، گرفتگی کانال‌های حافظه را تشخیص دهید و دروازه‌های سخت جلوگیری از نشت کلیدهای محرمانه را اعمال کنید — فقط با کتابخانه استاندارد Python 3 و بدون هیچ وابستگی خارجی.

> **پیش از شروع این دو اصل را بخوانید**
>
> 1. **مبتنی بر دفتر ثبت پیکره**: این ابزار فقط ورودی‌های ثبت‌شده در `scripts/wuxing_sandbox.py` را ممیزی می‌کند؛ **فایل‌های PDF خام را پارس نمی‌کند** و از اسناد دلخواه رویداد استخراج نمی‌کند.
> 2. **مرز تعهد قطعی**: ما تنها **ورودی یکسان = خروجی یکسان، تکرارپذیری و ممیزی‌پذیری** را تضمین می‌کنیم؛ **هیچ تضمینی درباره دقت مدل یا نبود توهم (zero hallucination) داده نمی‌شود**.

---

## شروع سریع (راستی‌آزمایی در ۱۰ دقیقه)

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cd memory-flow-dynamics-skill

# 1. بررسی تطابق بایت‌به‌بایت خروجی
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2. اجرای سناریوی آموزشی ۱۰ دقیقه‌ای (گرفتگی کانال + نشت توکن آزمایشی در .docx)
python3 examples/case-clogged-and-leak/run_case.py

# 3. اسکن یک فایل با دروازه کلیدهای محرمانه G1
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx
```

## خط مبنای مخزن عمومی (در صورت کوچک‌ترین مغایرت متوقف شوید)

| مورد بررسی | خط مبنای مورد انتظار |
|---|---|
| اجرای دوگانه `--self-test` با `cmp` | تطابق کامل بایت‌به‌بایت (`IDENTICAL`) |
| `scripts/wuxing_sandbox.py` | حجم 41,970 B، هش SHA-256 با پیشوند `1f32725b…` |
| `simulation/events/wuxing_events.jsonl` (تولیدشده با `--out`) | 71 سطر، هش SHA-256 با پیشوند `31531e32…` |
| کانال پلکانی (`--stagger`) | مقدار `C_den` در بازه 0.5000–0.6667 و `gold_hist`: `normal: 44` و `clogged: 0` |
| کانال بازپخش (`--no-stagger`) | مقدار `C_den` برابر 1.0 و برای هر کانال `clogged: 1` / `normal: 16` |
| شناسایی توکن در G1 | `BLOCKED_CREDENTIAL`، مقدار `admitted_events=0` و فقط `<REDACTED>` (صفر نمایش از توکن) |

## چهار دروازه سخت (G1–G5)

- **دروازه G1 (کلیدهای محرمانه)**: متن ساده و فایل‌های بازشده `.docx/.xlsx/.pptx` در مسیر `word|xl|ppt/*.xml` را اسکن می‌کند. الگوهای `ghp_`، `github_pat_`، `ghs_`، `sk-`، `AKIA` و `PRIVATE KEY` را با `admitted_events=0` مسدود و فقط `<REDACTED>` ثبت می‌کند.
- **دروازه G3 (زمان‌بندی پلکانی)**: نوشتن در هر کانال را به حداکثر ۱ اتم جدید در هر دور محدود می‌کند (`base_i = i mod 5`, `stride = 5`) و بازپخش دسته‌ای را در کانال جداگانه replay ایزوله نگه می‌دارد.
- **دروازه G4 (کالیبراسیون آفلاین)**: مقدار ثابت `R_p^pool = 1.0` در حالت آفلاین را با برچسب `STUB_BIAS (unavailable offline)` نشانه‌گذاری می‌کند و برای مقایسه فقط `R_p^conv` مجاز است.
- **دروازه G5 (قفل خط مبنا)**: هش SHA-256 فایل‌های هسته را قفل نگه می‌دارد؛ قابلیت‌های جدید باید در فایل‌های مجزا اضافه شوند.

## یکپارچه‌سازی CI و قالب گزارش ممیزی

- **GitHub Action**: خط `uses: Deepmind-hub777/memory-flow-dynamics-skill@main` را به گردش‌کار اضافه کنید تا G1، G5 و `--self-test` در هر PR اجرا شوند.
- **گزارش ممیزی**: قالب خام در `templates/audit-report-template.md` و نمونه تکمیل‌شده در `examples/case-clogged-and-leak/sample-audit-report.md` قرار دارد.
- **مهارت عامل (Skill)**: فایل `SKILL.md` را مستقیم در جریان کاری Claude، Gemini، Codex یا Doubao بارگذاری کنید.

## مجوز

کد MIT و مستندات CC BY 4.0. به `LICENSE` مراجعه کنید.
