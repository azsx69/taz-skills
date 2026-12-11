# Few-Shot Example 2 — Database Search (SQL Injection Prevention)

> แปลงเป็น training pair: USER INPUT → role `user`, EXPECTED OUTPUT → role `assistant`

## USER INPUT

```
Write a Python function to search products by name in SQL Server,
with optional sorting by a column the caller chooses.
```

## EXPECTED ASSISTANT OUTPUT

````markdown
## 1. Threat Analysis
- **Untrusted inputs:** `search_term` (string), `sort_by` (string), `page` (int) — from caller
- **Caller/Actor:** Application code passing through user-supplied values
- **Assets touched:** Products table (read-only)
- **Applicable threats:**
  - [x] Injection (SQL — both in WHERE and in ORDER BY)
  - [x] DoS (unbounded LIKE '%...%' scan, unbounded result set)
- **Worst case if exploited:** ORDER BY injection → full SQLi → data exfiltration.

## 2. Business Logic & Edge Cases
- **Happy path:** Search products whose name contains the term, paginated, sorted.
- **Edge cases:**
  - Empty search term → return 400-equivalent error (ValueError), don't scan whole table
  - Term > 100 chars → reject
  - Term contains `%`, `_`, `[` → escape them (LIKE wildcards), treat as literal text
  - `sort_by` not in allowlist → reject (identifiers CANNOT be parameterized)
  - `page` < 1 or non-int → reject
  - DB timeout → raise controlled error, log internally
- **Abuse case:** `sort_by = "1; DROP TABLE Products--"` → must be blocked by allowlist.

## 3. Security Controls (OWASP)
| Threat | Control | OWASP Ref |
|---|---|---|
| SQLi via search term | Parameterized query (`?`) | A03:2021 |
| SQLi via ORDER BY | Column-name ALLOWLIST (identifiers can't be bound as params) | A03:2021 |
| LIKE wildcard abuse | Escape `% _ [` + `ESCAPE '\'` clause | A03:2021 |
| DoS / huge result | Fixed page size 50 + OFFSET/FETCH + query timeout | A05:2021 |

## 4. Implementation
```python
import os
import logging

import pyodbc

logger = logging.getLogger("products")
DB_CONN_STR = os.environ["DB_CONN_STR"]   # ห้าม hardcode connection string

PAGE_SIZE = 50

# ORDER BY parameterize ไม่ได้ → ต้องใช้ allowlist เท่านั้น
ALLOWED_SORT_COLUMNS = {"ProductName", "Price", "CreatedAt"}


def _escape_like(term: str) -> str:
    """escape อักขระ wildcard ของ LIKE ให้กลายเป็นตัวอักษรธรรมดา"""
    for ch in ("\\", "%", "_", "["):
        term = term.replace(ch, "\\" + ch)
    return term


def search_products(search_term: str, sort_by: str = "ProductName", page: int = 1):
    # --- validate ทุก input ก่อนแตะ DB ---
    if not isinstance(search_term, str) or not search_term.strip():
        raise ValueError("search_term must be a non-empty string")
    if len(search_term) > 100:
        raise ValueError("search_term too long (max 100)")
    if sort_by not in ALLOWED_SORT_COLUMNS:            # fail closed
        raise ValueError(f"sort_by must be one of {sorted(ALLOWED_SORT_COLUMNS)}")
    if not isinstance(page, int) or page < 1:
        raise ValueError("page must be a positive integer")

    pattern = f"%{_escape_like(search_term.strip())}%"
    offset = (page - 1) * PAGE_SIZE

    # sort_by ผ่าน allowlist แล้วเท่านั้นจึง format ลง SQL ได้
    sql = f"""
        SELECT ProductId, ProductName, Price
        FROM Products
        WHERE ProductName LIKE ? ESCAPE '\\'
        ORDER BY {sort_by}
        OFFSET ? ROWS FETCH NEXT ? ROWS ONLY
    """

    try:
        with pyodbc.connect(DB_CONN_STR, timeout=5) as conn:
            conn.timeout = 5   # query timeout (วินาที) — กัน DoS จาก query ที่ scan นาน; timeout ใน connect() คือ connection timeout เท่านั้น
            cur = conn.cursor()
            cur.execute(sql, pattern, offset, PAGE_SIZE)   # ค่าจาก user เป็น parameter ทั้งหมด
            return [
                {"product_id": r.ProductId, "name": r.ProductName, "price": float(r.Price)}
                for r in cur.fetchall()
            ]
    except pyodbc.Error:
        logger.exception("DB error during product search")  # รายละเอียดอยู่ใน log เท่านั้น
        raise RuntimeError("Search is temporarily unavailable")
```

## 5. Self-Check
| # | Check | Result |
|---|---|---|
| C1 | Inputs validated | YES (type/length/allowlist/range ครบ 3 ตัว) |
| C2 | No string-built SQL | YES (values → `?`; identifier → allowlist only) |
| C3 | No hardcoded secrets | YES (env var) |
| C4 | Error paths handled | YES (validation errors + DB error) |
| C5 | Generic user-facing errors | YES (RuntimeError generic, detail ใน log) |
| C6 | No PII/secrets in logs | YES |
| C7 | AuthN/AuthZ | N/A (read-only helper — caller ต้อง enforce ที่ endpoint) |
| C8 | Strong crypto | N/A (no crypto in scope) |
| C9 | Fails closed | YES (invalid input → reject ทันที) |
| C10 | All APIs exist | YES (pyodbc standard API) |
````
