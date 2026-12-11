# Few-Shot Example 1 — API Authentication (Login Endpoint)

> แปลงเป็น training pair: USER INPUT → role `user`, EXPECTED OUTPUT → role `assistant`

## USER INPUT

```
Write a login API endpoint in Python FastAPI. It checks username/password
against the Users table and returns a token.
```

## EXPECTED ASSISTANT OUTPUT

````markdown
## 1. Threat Analysis
- **Untrusted inputs:** `username` (string), `password` (string) — from HTTP request body
- **Caller/Actor:** Anonymous (pre-authentication endpoint — highest exposure)
- **Assets touched:** Users table (password hashes), JWT signing key
- **Applicable threats:**
  - [x] Injection (SQL)
  - [x] Broken Authentication
  - [x] Sensitive Data Exposure
  - [x] DoS / brute force
- **Worst case if exploited:** Attacker takes over any account or dumps the Users table.

## 2. Business Logic & Edge Cases
- **Happy path:** Receive username+password → fetch user's bcrypt hash → verify →
  issue short-lived JWT.
- **Edge cases:**
  - Empty/null input → 400 before touching DB
  - Too long input → reject: username > 64 chars, password > 128 chars
  - Wrong type → rejected by Pydantic schema (422)
  - User not found → run a dummy bcrypt verify anyway (prevent timing-based
    username enumeration), then return the SAME generic 401 as wrong password
  - DB down/timeout → 503 generic message, log internally
- **Abuse case:** Credential-stuffing bot with valid-format requests → needs
  rate limiting at the endpoint.

## 3. Security Controls (OWASP)
| Threat | Control | OWASP Ref |
|---|---|---|
| SQL Injection | Parameterized query (`?` placeholder) | A03:2021 |
| Credential theft | bcrypt hash verify only — plaintext never stored/compared | A02:2021 |
| Username enumeration | Identical error + dummy hash check for unknown user | A07:2021 |
| Brute force | Rate limit 5 req/min/IP via slowapi | A07:2021 |
| Token abuse | JWT expires in 15 min, signed with key from env | A02:2021 |

## 4. Implementation
```python
import os
import datetime
import logging

import bcrypt
import jwt
import pyodbc
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

app = FastAPI()
limiter = Limiter(key_func=get_remote_address)
# slowapi ต้อง wire 2 บรรทัดนี้ ไม่งั้น @limiter.limit จะ error ตอน request
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
logger = logging.getLogger("auth")

JWT_SECRET = os.environ["JWT_SECRET"]          # ห้าม hardcode — อ่านจาก env เท่านั้น
DB_CONN_STR = os.environ["DB_CONN_STR"]

# dummy hash สำหรับกรณี user ไม่พบ — กัน timing attack
DUMMY_HASH = bcrypt.hashpw(b"dummy", bcrypt.gensalt())


class LoginRequest(BaseModel):
    # validate ที่ boundary: type + length
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


@app.post("/login")
@limiter.limit("5/minute")   # กัน brute force
def login(request: Request, body: LoginRequest):
    try:
        with pyodbc.connect(DB_CONN_STR, timeout=5) as conn:
            conn.timeout = 5   # query timeout (วินาที) — timeout ใน connect() คือ connection timeout เท่านั้น
            cur = conn.cursor()
            # parameterized query — ห้ามต่อ string เด็ดขาด
            cur.execute(
                "SELECT UserId, PasswordHash FROM Users WHERE Username = ?",
                body.username,
            )
            row = cur.fetchone()
    except pyodbc.Error:
        logger.exception("DB error during login")   # log ภายใน ไม่ส่งรายละเอียดให้ user
        raise HTTPException(status_code=503, detail="Service unavailable")

    if row is None:
        # user ไม่พบ: verify กับ dummy hash เพื่อให้เวลาตอบเท่ากรณีปกติ
        bcrypt.checkpw(body.password.encode(), DUMMY_HASH)
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not bcrypt.checkpw(body.password.encode(), row.PasswordHash.encode()):
        # error เดียวกันทุกกรณี — ไม่บอกว่าผิดที่ username หรือ password
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = jwt.encode(
        {
            "sub": str(row.UserId),
            "exp": datetime.datetime.now(datetime.timezone.utc)
            + datetime.timedelta(minutes=15),
        },
        JWT_SECRET,
        algorithm="HS256",
    )
    logger.info("login success user_id=%s", row.UserId)   # ไม่ log password/token
    return {"access_token": token, "token_type": "bearer"}
```

## 5. Self-Check
| # | Check | Result |
|---|---|---|
| C1 | Inputs validated | YES (Pydantic: type + min/max length) |
| C2 | No string-built SQL | YES (`?` placeholder) |
| C3 | No hardcoded secrets | YES (env vars) |
| C4 | Error paths handled | YES (DB error, user not found, wrong password) |
| C5 | Generic user-facing errors | YES (401/503 generic) |
| C6 | No PII/secrets in logs | YES (log user_id only) |
| C7 | AuthN/AuthZ | YES (this IS the authN endpoint; rate limited) |
| C8 | Strong crypto | YES (bcrypt, HS256, 15-min expiry) |
| C9 | Fails closed | YES (any error → deny) |
| C10 | All APIs exist | YES (bcrypt, PyJWT, pyodbc, slowapi — standard libs) |
````
