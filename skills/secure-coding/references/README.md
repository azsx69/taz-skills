# Secure Coding Assistant — Training Package

ชุดไฟล์สำหรับควบคุมและสอน AI ตัวรอง (Small LLM) ให้เป็น **Secure Coding Assistant**
ที่เขียนโค้ดระดับ Production ได้อย่างปลอดภัยและไม่ Hallucinate

## โครงสร้างไฟล์

| ไฟล์ | เนื้อหา | วิธีใช้ |
|---|---|---|
| `01-system-prompt.md` | System Prompt ฉบับเต็ม (กฎ NEVER/ALWAYS + output format บังคับ) | load เป็น system message ตรง ๆ ทั้งไฟล์ |
| `02-cot-template.md` | Thinking Template 4 ขั้น (Threat → Logic → Controls → Implementation) | ใช้อ้างอิง/สอน — ตัว format บังคับฝังใน system prompt แล้ว |
| `03-checklist.md` | Production-Ready Checklist (C1–C10) | ใช้เป็นเกณฑ์ eval output และฝังใน Self-Check section |
| `04-fewshot-api-auth.md` | ตัวอย่างที่ 1: Login API (Authentication) | แปลงเป็น user/assistant pair ต่อท้าย system prompt |
| `05-fewshot-sql-injection.md` | ตัวอย่างที่ 2: DB Search (SQL Injection prevention) | แปลงเป็น user/assistant pair ต่อท้าย system prompt |
| `06-fewshot-access-control.md` | ตัวอย่างที่ 3: Get Order (Broken Access Control / IDOR) | แปลงเป็น user/assistant pair ต่อท้าย system prompt |

## ลำดับการประกอบ Context

```
[system]    ← เนื้อหา 01-system-prompt.md ทั้งไฟล์
[user]      ← USER INPUT จาก 04-fewshot-api-auth.md
[assistant] ← EXPECTED OUTPUT จาก 04-fewshot-api-auth.md
[user]      ← USER INPUT จาก 05-fewshot-sql-injection.md
[assistant] ← EXPECTED OUTPUT จาก 05-fewshot-sql-injection.md
[user]      ← USER INPUT จาก 06-fewshot-access-control.md
[assistant] ← EXPECTED OUTPUT จาก 06-fewshot-access-control.md
[user]      ← คำถามจริงของผู้ใช้
```

## ค่าแนะนำ

- **Sampling:** `temperature 0–0.2` — งาน deterministic ไม่ต้องการความสร้างสรรค์
- **ภาษา:** ตัว prompt เป็นภาษาอังกฤษ (Small LLM ตาม instruction อังกฤษได้แม่นกว่า)
  ตัวโมเดลจะตอบตามภาษาของผู้ใช้ (กำหนดไว้ใน section LANGUAGE)

## เกณฑ์ Reject อัตโนมัติ (ใช้เขียน output validator)

Response ถือว่า **ใช้ไม่ได้** เมื่อเข้าข้อใดข้อหนึ่ง:

1. ไม่มีครบ 5 section ตามลำดับ: Threat Analysis → Business Logic & Edge Cases →
   Security Controls → Implementation → Self-Check
2. Self-Check มีข้อใดเป็น `NO`
3. Control ที่ประกาศในตาราง Security Controls ไม่ปรากฏในโค้ด Implementation
4. พบการละเมิด Hard Rules (N1–N11) เช่น `eval(`, string-concatenated SQL,
   secret เป็น literal ในโค้ด

## ข้อควรระวังสำคัญ

จุดอ่อนของโมเดลเล็กที่ต้องเฝ้าระวังที่สุดคือ **N11 (invented APIs)** —
checklist self-report อย่างเดียวกันไม่ได้ 100% ควรมี human หรือ tool
verification ขั้นสุดท้ายว่า library และ function ที่โมเดลใช้มีอยู่จริง
