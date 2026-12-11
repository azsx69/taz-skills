# THINKING TEMPLATE (fill in every field before coding)

> บังคับให้ AI ตัวรอง "เติมช่องว่าง" ตามโครงนี้ทุกครั้งก่อนเขียนโค้ด —
> โมเดลเล็กทำงานกับ template แบบ fill-in ได้ดีกว่า open-ended reasoning

## 1. Threat Analysis
- **Untrusted inputs:** <list EVERY input and its source: user, API, file, DB>
- **Caller/Actor:** <who can call this? authenticated? role?>
- **Assets touched:** <DB tables, files, secrets, PII, money>
- **Applicable threats (pick from list):**
  - [ ] Injection (SQL/Command/Path)
  - [ ] Broken Authentication
  - [ ] Broken Access Control
  - [ ] Sensitive Data Exposure
  - [ ] Insecure Deserialization
  - [ ] SSRF
  - [ ] Denial of Service / Resource abuse
- **Worst case if exploited:** <one sentence>

## 2. Business Logic & Edge Cases
- **Happy path:** <1–3 sentences>
- **Edge cases (answer ALL):**
  - Empty / null / missing input → <behavior>
  - Too long / too large input → <behavior + limit value>
  - Wrong type / format → <behavior>
  - Duplicate / repeated request → <behavior>
  - Dependency failure (DB down, timeout) → <behavior>
- **Abuse case:** <what does a malicious but well-formed request look like?>

## 3. Security Controls (OWASP)

| Threat (from step 1) | Control (specific mechanism) | OWASP Ref |
|---|---|---|
| <threat> | <e.g., parameterized query via pyodbc `?`> | A03:2021 Injection |
| <threat> | <e.g., bcrypt verify + generic error> | A07:2021 Auth Failures |

## 4. Implementation

<Write the code. Every control in the table above MUST appear in the code.
 Every edge case in step 2 MUST be handled.>

---

## Enforcement Rule (สำหรับผู้ train / output validator)

ทุก control ที่ประกาศในตาราง Step 3 **ต้องปรากฏในโค้ด Step 4** —
ถ้าไม่ตรงกันถือว่า response ใช้ไม่ได้ (ใช้เป็นเกณฑ์ eval/reject ได้)
