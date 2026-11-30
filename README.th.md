[English](README.md) | [简体中文](README.zh-CN.md) | [ภาษาไทย](README.th.md) | [العربية](README.ar.md) | [فارسی](README.fa.md) | [Español](README.es.md)

# memory-flow-dynamics · เครื่องตรวจรางความจำ AI

**เครื่องมือตรวจรางความจำแบบกำหนดผลแน่นอนสำหรับ AI Agent**
ตรวจซ้ำผลลัพธ์ได้ทุกไบต์ ดักจับรางความจำอุดตัน และบล็อกคีย์ลับรั่วไหล — ใช้ Python 3 มาตรฐานล้วน ไม่ต้องลงไลบรารีเพิ่ม

> **อ่านสองข้อนี้ก่อนใช้งาน**
>
> 1. **ขับเคลื่อนด้วยทะเบียนข้อมูลเท่านั้น**: เครื่องมือนี้ตรวจเฉพาะรายการคลังข้อมูลที่ลงทะเบียนไว้ใน `scripts/wuxing_sandbox.py` **ไม่แยกข้อความจากไฟล์ PDF ดิบ** และไม่ดึงเหตุการณ์จากเอกสารทั่วไปอัตโนมัติ
> 2. **ขอบเขตที่ชัดเจน**: เรารับรองเฉพาะ **อินพุตเดิมได้ผลเดิม ทำซ้ำได้ และตรวจสอบย้อนหลังได้** แต่ **ไม่รับรองความแม่นยำของโมเดลหรือการปลอดอาการหลอน (zero hallucination)**

---

## เริ่มใช้งานใน 10 นาที

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cd memory-flow-dynamics-skill

# 1. รันตรวจสอบตัวเองสองครั้งเทียบทีละไบต์
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2. รันกรณีศึกษา 10 นาที (รางอุดตัน + ไฟล์ .docx ที่มีโทเคนจำลอง)
python3 examples/case-clogged-and-leak/run_case.py

# 3. สแกนไฟล์เดี่ยวผ่านด่านตรวจคีย์ลับ G1
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx
```

## ค่ามาตรฐานอ้างอิง (หากไม่ตรงให้หยุดทันที ห้ามปรับพารามิเตอร์ให้ผ่าน)

| รายการตรวจ | ค่ามาตรฐานที่ต้องตรง |
|---|---|
| `--self-test` 2 ครั้ง (`cmp`) | ตรงกันทุกไบต์ (`IDENTICAL`) |
| `scripts/wuxing_sandbox.py` | 41,970 B, SHA-256 `1f32725b…` |
| `simulation/events/wuxing_events.jsonl` (สร้างโดย `--out`) | 71 บรรทัด, SHA-256 `31531e32…` |
| ช่องสลับรอบ (`--stagger`) | `C_den` 0.5000–0.6667, `gold_hist`: `normal: 44`, `clogged: 0` |
| ช่องเล่นซ้ำ (`--no-stagger`) | `C_den` 1.0, `clogged: 1` / `normal: 16` ต่อราง |
| เมื่อด่าน G1 ดักจับได้ | `BLOCKED_CREDENTIAL`, `admitted_events=0`, บันทึกเพียง `<REDACTED>` (ไม่พิมพ์โทเคนซ้ำเลย) |

## ด่านตรวจแข็ง 4 ชั้น (G1–G5)

- **G1 (ด่านคีย์ลับ)**: สแกนข้อความตรงและแตกไฟล์ `.docx/.xlsx/.pptx` ตรวจ `word|xl|ppt/*.xml` หากพบ `ghp_`, `github_pat_`, `ghs_`, `sk-`, `AKIA` หรือ `PRIVATE KEY` ให้บล็อกทันที (`admitted_events=0`) และบันทึกแค่ `<REDACTED>`
- **G3 (จัดรอบสลับ)**: จำกัดการเขียนไม่เกิน 1 อะตอมใหม่ต่อรางต่อรอบ (`base_i = i mod 5`, `stride = 5`) และแยกการเล่นซ้ำแบบกลุ่มไว้ในช่อง replay
- **G4 (ปรับเทียบออฟไลน์)**: ในโหมดออฟไลน์ ค่า `R_p^pool = 1.0` ต้องติดป้าย `STUB_BIAS (unavailable offline)` ห้ามนำไปอ้างอิง ให้ใช้ `R_p^conv` เปรียบเทียบเท่านั้น
- **G5 (ล็อกไฟล์หลัก)**: ล็อกค่า SHA-256 ของสคริปต์และเอกสารหลัก ห้ามแก้ทับ ให้สร้างไฟล์ใหม่เมื่อเพิ่มฟีเจอร์

## การเชื่อมต่อ CI และแม่แบบรายงาน

- **GitHub Action**: เพิ่ม `uses: Deepmind-hub777/memory-flow-dynamics-skill@main` เพื่อรัน G1, G5 และ `--self-test` อัตโนมัติทุก PR
- **รายงานตรวจสอบ**: ใช้แม่แบบ `templates/audit-report-template.md` (ดูตัวอย่างที่กรอกแล้วที่ `examples/case-clogged-and-leak/sample-audit-report.md`)
- **Agent Skill**: โหลด `SKILL.md` เข้าใช้งานใน Claude, Gemini, Codex หรือ Doubao ได้ทันที

## สัญญาอนุญาต

โค้ด MIT เอกสาร CC BY 4.0 ดู `LICENSE`
