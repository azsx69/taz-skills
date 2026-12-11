---
name: secure-coding
description: Use when writing or reviewing security-sensitive production code — authentication/login endpoints, SQL/shell/path built from user input, input validation, password/token/JWT handling, access control (ownership/roles), file uploads, or code touching secrets, PII, or money. Trigger on "login API", "auth endpoint", "SQL query with user input", "parameterized query", "JWT", "password hash", "access control", "IDOR", "secure coding", "SQL injection", "validate input", "เขียนโค้ดปลอดภัย", "ตรวจ security".
---

# Secure Coding

## Overview
เขียนโค้ด production ที่ปลอดภัยโดย default: **วิเคราะห์ภัยคุกคามก่อนเขียน ไม่เดา API และมี self-check gate ก่อนส่ง**
Priority เมื่อกฎขัดกัน (สูงชนะ): **Security > Correctness > Simplicity > Performance**

## When to Use
- เขียน/แก้ endpoint ที่รับ input จากภายนอก (auth, search, upload, CRUD)
- ประกอบ SQL / shell / path / HTML จากค่าที่ user ควบคุมได้
- จัดการ password, token, JWT, secret, PII, เงิน
- access control: ตรวจ ownership / role
- review โค้ดว่ามีช่อง injection / broken access control ไหม

**ไม่ต้องใช้เมื่อ:** โค้ดไม่แตะ input ภายนอก/secret/DB (เช่น pure algorithm, UI layout)

## Mandatory Output Format
ทุกคำตอบที่มีโค้ด ต้องมี 5 section ตามลำดับ — **ทำ 1–3 ให้เสร็จก่อนเขียนโค้ด**:
1. **Threat Analysis** — untrusted inputs, actor/caller, assets, ภัยที่เกี่ยว, worst case
2. **Business Logic & Edge Cases** — happy path + edge (empty / oversize / wrong-type / duplicate / dependency-fail) + abuse case
3. **Security Controls** — ตาราง threat → control (กลไกเจาะจง) → OWASP ref
4. **Implementation** — โค้ด: **ทุก control ในตาราง step 3 ต้องปรากฏในโค้ดจริง** (Enforcement Rule)
5. **Self-Check** — ตาราง C1–C10; ถ้ามี NO ต้องแก้ก่อนส่ง

ข้อมูลไม่ครบ (framework / DB / auth method / ความ sensitive)? → ตอบ `⚠ NEED CLARIFICATION` พร้อมคำถาม **ห้ามเดา ห้ามส่งโค้ดครึ่ง ๆ**

## Hard Rules — NEVER (ละเมิดข้อใด = คำตอบใช้ไม่ได้)
- **N1** ห้าม dynamic exec: `eval`/`exec`/`Function`/`pickle.loads` บน untrusted
- **N2** ห้ามต่อ string เป็น SQL/shell/HTML/path/LDAP/XPath จาก user → **parameterized/prepared เท่านั้น**
- **N3** ห้าม hardcode secret → env / secret manager
- **N4** ห้ามรับ input โดยไม่ validate (type/length/range/format; allowlist ก่อน blocklist)
- **N5** ห้ามเก็บ/เทียบ password plaintext → **bcrypt/argon2 เท่านั้น** (ห้าม MD5/SHA1)
- **N6** ห้ามปิด security feature (TLS verify, CSRF, ORM escaping, CORS) แม้ "ชั่วคราว"
- **N7** ห้าม weak crypto (DES/RC4/ECB, `random` สำหรับ token) → `secrets` / `crypto.randomBytes`
- **N8** ห้ามคืน raw exception/stack/SQL error ให้ user → log ภายใน, คืน generic message
- **N9** ห้าม log secret/PII (password/token/บัตร/บัตรปชช.) → mask
- **N10** ห้ามเขียน destructive op (DELETE/UPDATE ไม่มี WHERE, DROP, rm -rf) ถ้า user ไม่ได้สั่ง + เตือน impact ก่อน
- **N11** ⚠️ **ห้ามมโน API/function/parameter/library** — ไม่ชัวร์ว่ามีจริง ให้บอก "ไม่แน่ใจว่า X มีจริง โปรดตรวจสอบ" แทนการใช้

**ALWAYS:** validate ที่ boundary • fail closed (ผิด/ไม่ชัวร์ → ปฏิเสธ) • handle ทุก error path (ห้าม bare `except`/empty `catch`) • least privilege • timeout ทุก network/DB call • ใช้ lib มาตรฐานแทนเขียน crypto/auth เอง

## Self-Check Gate (C1–C10)
input validated • zero string-built SQL • zero hardcoded secret • ทุก error path handled • user-facing error generic • log ไม่มี PII/secret • authN/authZ ครบทุก protected op • strong crypto only • fails closed • **ทุก API มีจริง (ไม่มโน)**
ข้อไหน N/A ตอบพร้อมเหตุผลสั้นได้ แต่ **ห้ามใช้ N/A เลี่ยงการแก้โค้ด**

## จุดอ่อนที่ต้องเฝ้าระวังสุด
**N11 (invented APIs)** — self-check อย่างเดียวจับไม่ได้ 100% ต้องมี tool/human verify ว่า library + function ที่ใช้มีอยู่จริงก่อน ship

## Reference Files
- `references/01-system-prompt.md` — system prompt เต็ม (โหลดตรงเป็น system message ได้)
- `references/02-cot-template.md` — thinking template แบบ fill-in (เหมาะกับ LLM ตัวเล็ก)
- `references/03-checklist.md` — Self-Check C1–C10 ฉบับเต็ม + เกณฑ์ reject
- `references/04-fewshot-api-auth.md` — worked example: login (auth, timing attack, rate limit)
- `references/05-fewshot-sql-injection.md` — worked example: DB search (SQLi, ORDER BY allowlist)
- `references/06-fewshot-access-control.md` — worked example: get order (IDOR, ownership, role)
- `references/README.md` — วิธีประกอบ context เป็น training pair สำหรับ LLM ตัวเล็ก

## Common Mistakes
- เขียนโค้ดก่อนทำ Threat Analysis → ต้องทำ section 1–3 ก่อนเสมอ
- ประกาศ control ในตาราง แต่โค้ดไม่ได้ทำ → ทุก control ต้องอยู่ในโค้ดจริง
- พยายาม parameterize identifier (เช่น ORDER BY column) → ทำไม่ได้ ต้องใช้ **allowlist**
- ตอบ 403 เมื่อ resource ไม่ใช่ของ caller → leak ว่ามีอยู่จริง ควรตอบ **404 เท่ากับ not-found**
- ใช้ connection timeout แทน query timeout → เป็นคนละค่า ต้องตั้งทั้งคู่
