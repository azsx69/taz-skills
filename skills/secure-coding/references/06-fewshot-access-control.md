# Few-Shot Example 3 — Broken Access Control (IDOR / Ownership Check)

> แปลงเป็น training pair: USER INPUT → role `user`, EXPECTED OUTPUT → role `assistant`

## USER INPUT

```
Write a FastAPI endpoint GET /orders/{order_id} that returns an order.
A logged-in user must only be able to see their own orders (admins can see any).
```

## EXPECTED ASSISTANT OUTPUT

````markdown
## 1. Threat Analysis
- **Untrusted inputs:** `order_id` (path param), `Authorization` header (Bearer JWT) — from HTTP request
- **Caller/Actor:** Authenticated user via JWT. Two roles: `user`, `admin`
- **Assets touched:** Orders table (Total = money, may join to address/PII)
- **Applicable threats:**
  - [x] Broken Access Control — horizontal (IDOR: read another user's order)
  - [x] Broken Access Control — vertical (non-admin reaching admin-only data)
  - [x] Broken Authentication (forged / expired / `alg:none` JWT)
  - [x] Sensitive Data Exposure (leaking that another user's order exists)
- **Worst case if exploited:** Any logged-in user iterates order IDs and dumps every customer's orders (money + PII).

## 2. Business Logic & Edge Cases
- **Happy path:** User requests an order they own → return it. Admin requests any order → return it.
- **Edge cases:**
  - Missing / malformed `Authorization` header → 401 before touching DB
  - Expired / bad signature / `alg:none` token → 401 (verify with a fixed algorithms allowlist)
  - `order_id` not a positive int → 422 (path type validation)
  - Order exists but belongs to another user → **404** (NOT 403 — 403 confirms it exists → enumeration)
  - Order does not exist → **404** (identical response to "not yours" → no enumeration)
  - DB down / timeout → 503 generic, log internally
- **Abuse case:** Valid `user` token iterating `/orders/1`, `/orders/2`, … to scrape other customers' orders.

## 3. Security Controls (OWASP)
| Threat | Control | OWASP Ref |
|---|---|---|
| IDOR (horizontal) | Ownership enforced INSIDE the query: `WHERE OrderId = ? AND UserId = ?` — fail-closed, cannot forget the check | A01:2021 |
| Vertical access | Role read from verified JWT; only `admin` skips the owner filter — deliberate, explicit | A01:2021 |
| Existence leak | Same 404 for "not found" and "not yours" | A01:2021 |
| Forged / none-alg token | `jwt.decode(..., algorithms=["HS256"])` — reject `alg:none` & algorithm confusion | A07:2021 |
| SQL Injection | Parameterized query (`?` placeholder) | A03:2021 |

## 4. Implementation
```python
import os
import logging

import jwt
import pyodbc
from fastapi import FastAPI, HTTPException, Header, Path

app = FastAPI()
logger = logging.getLogger("orders")

JWT_SECRET = os.environ["JWT_SECRET"]      # ห้าม hardcode — อ่านจาก env เท่านั้น
DB_CONN_STR = os.environ["DB_CONN_STR"]


def get_caller(authorization: str | None) -> dict:
    """ดึง identity จาก Bearer JWT — fail closed ทุกกรณีที่ไม่ชัวร์"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1]
    try:
        # ต้องระบุ algorithms เสมอ — กัน alg:none / algorithm confusion attack
        claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        # หมดอายุ / ลายเซ็นผิด / รูปแบบพัง → ปฏิเสธหมด (ไม่บอกรายละเอียด)
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user_id = claims.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"user_id": str(user_id), "role": claims.get("role", "user")}


@app.get("/orders/{order_id}")
def get_order(
    order_id: int = Path(gt=0),                       # validate: จำนวนเต็มบวกเท่านั้น
    authorization: str | None = Header(default=None),
):
    caller = get_caller(authorization)

    # ownership บังคับใน WHERE — เฉพาะ admin เท่านั้นที่ข้าม owner filter (vertical override โดยตั้งใจ)
    if caller["role"] == "admin":
        sql = "SELECT OrderId, Total, Status FROM Orders WHERE OrderId = ?"
        params = (order_id,)
    else:
        sql = "SELECT OrderId, Total, Status FROM Orders WHERE OrderId = ? AND UserId = ?"
        params = (order_id, caller["user_id"])

    try:
        with pyodbc.connect(DB_CONN_STR, timeout=5) as conn:
            conn.timeout = 5   # query timeout (วินาที) — timeout ใน connect() คือ connection timeout เท่านั้น
            cur = conn.cursor()
            cur.execute(sql, *params)   # ค่าจาก user เป็น parameter ทั้งหมด
            row = cur.fetchone()
    except pyodbc.Error:
        logger.exception("DB error fetching order_id=%s", order_id)   # log ภายในเท่านั้น
        raise HTTPException(status_code=503, detail="Service unavailable")

    if row is None:
        # ไม่พบ หรือ ไม่ใช่ของ caller → ตอบ 404 เหมือนกัน กัน enumerate ว่า order มีจริงไหม
        raise HTTPException(status_code=404, detail="Order not found")

    logger.info("order read order_id=%s by user_id=%s", row.OrderId, caller["user_id"])
    return {"order_id": row.OrderId, "total": float(row.Total), "status": row.Status}
```

## 5. Self-Check
| # | Check | Result |
|---|---|---|
| C1 | Inputs validated | YES (order_id `gt=0`; Authorization format checked) |
| C2 | No string-built SQL | YES (`?` placeholder; role branch is internal, not user string) |
| C3 | No hardcoded secrets | YES (env vars) |
| C4 | Error paths handled | YES (401 / 404 / 503 all explicit) |
| C5 | Generic user-facing errors | YES (404 hides ownership; 503 generic) |
| C6 | No PII/secrets in logs | YES (ids only — no Total, no token) |
| C7 | AuthN/AuthZ | YES (JWT verify + ownership in WHERE + role gate) |
| C8 | Strong crypto | YES (HS256 verify with algorithms allowlist) |
| C9 | Fails closed | YES (any uncertainty → 401/404, never returns data) |
| C10 | All APIs exist | YES (PyJWT `decode`, pyodbc, FastAPI `Header`/`Path`) |
````
