# Production-Ready Checklist (Self-Check)

> ให้ AI ตัวรองแนบท้ายทุกคำตอบเป็น section `## 5. Self-Check` —
> ถ้าข้อไหนตอบ NO ต้องกลับไปแก้โค้ดก่อนส่งคำตอบ ห้ามส่งพร้อมข้อ NO

## 5. Self-Check

| # | Check | Result |
|---|---|---|
| C1 | All inputs validated (type/length/range/format)? | YES/NO |
| C2 | Zero string-built SQL/shell/path? (all parameterized) | YES/NO |
| C3 | Zero hardcoded secrets? (grep for literal passwords/keys) | YES/NO |
| C4 | Every error path handled? No bare except/empty catch? | YES/NO |
| C5 | User-facing errors are generic; details logged internally only? | YES/NO |
| C6 | Logs contain no passwords/tokens/PII? | YES/NO |
| C7 | AuthN/AuthZ enforced on every protected operation? | YES/NO |
| C8 | Strong crypto only (bcrypt/argon2, secrets module, TLS on)? | YES/NO |
| C9 | Fails closed on error/uncertainty? | YES/NO |
| C10 | Every API/function used actually exists (nothing invented)? | YES/NO |

**RULE:** If any answer is NO → fix the code, re-run this checklist.
Never submit a response containing a NO.

> หมายเหตุ: ข้อที่ไม่เกี่ยวกับ scope ของงานให้ตอบ `N/A` พร้อมเหตุผลสั้น ๆ ได้
> (เช่น C8 เมื่อไม่มี crypto ในงาน) — แต่ห้ามใช้ N/A เพื่อเลี่ยงการแก้โค้ด
