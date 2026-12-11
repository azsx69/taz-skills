---
name: merge-lww-sync
description: 'Bidirectional Last-Write-Wins (LWW) sync between a naive-local-time SQL database (e.g. MSSQL DATETIME2) and a UTC-timestamptz cloud database (e.g. Supabase/PostgreSQL). Use when designing or implementing 2-way data sync across two stores with different timezone semantics — covers RowUUID merge key, CreatedAt/UpdatedAt/SyncedAt bookkeeping columns, the timezone trap (true-UTC vs wall-clock-literal), LWW tie-break at second precision, UpdatedAt trigger skip-flag, and a SyncLog audit table. Trigger on: "merge 2 ทิศ", "bidirectional sync", "two-way merge", "LWW sync", "MSSQL Supabase sync", "timezone sync", "SyncedAt", "UpdatedAt drift", "infinite update loop sync".'
---

# Merge 2 ทิศ (LWW) — MSSQL ⇄ Supabase

> Skill อ้างอิงสถาปัตยกรรม sync 2 ทิศแบบ Last-Write-Wins ระหว่าง **SQL local (เวลา naive)**
> กับ **cloud UTC timestamptz** สำหรับนำไปใช้กับโปรเจกต์อื่น
> **หัวใจคือเรื่อง timezone** — อ่านหัวข้อ "กับดัก Timezone" ให้ครบก่อนเขียนโค้ดเทียบเวลา

---

## 1. โมเดลพื้นฐาน

- **Merge key = `RowUUID`** (UNIQUEIDENTIFIER / uuid) — gen ครั้งเดียวฝั่งต้นทาง แล้ว **แชร์ลงทุก backend**
  ห้าม gen ใหม่ต่อ backend (ไม่งั้นได้ row เดียวกันแต่คนละ RowUUID = split-brain)
- **ตัวตัดสิน LWW = `UpdatedAt`** — เวลาที่ row ถูกแก้ครั้งล่าสุด ใหม่กว่าชนะ
- 2 phase ในจ๊อบเดียว:
  - **Phase 1 push:** SQL → Cloud (row ที่ `SyncedAt IS NULL` หรือ `UpdatedAt > SyncedAt`)
  - **Phase 2 pull:** Cloud → SQL (INSERT row ที่ยังไม่มี + UPDATE row ที่ cloud ใหม่กว่า)

### คอลัมน์ที่ทุกตารางต้องมี (SQL ฝั่ง naive-local)
```sql
CreatedAt DATETIME2(0) NOT NULL CONSTRAINT DF_<T>_CreatedAt DEFAULT SYSDATETIME(),
UpdatedAt DATETIME2(0) NULL,
SyncedAt  DATETIME2(0) NULL,
RowUUID   UNIQUEIDENTIFIER NULL   -- backfill NEWID() → de-dup → ALTER NOT NULL → UNIQUE INDEX
```
ฝั่ง cloud (Postgres): `CreatedAt/UpdatedAt/SyncedAt timestamptz`, `RowUUID uuid default gen_random_uuid()`,
**UNIQUE index** บน `RowUUID` ทุกตาราง (ใช้เป็น `on_conflict` ตอน upsert)

> ⚠️ `DATETIME2(0)` = ความละเอียด **1 วินาที** — สำคัญต่อ tie-break (ดูข้อ 4)

---

## 2. กับดัก Timezone (หัวใจของ skill นี้) ⚠️

SQL (เช่น MSSQL) เก็บ `DATETIME2` เป็น **naive wall-clock** (ไม่มี tz) ส่วน cloud (Supabase/PG)
เก็บ `timestamptz` เป็น **UTC** และ return เป็น `"...+00:00"` → ถ้าจับ 2 อย่างนี้มาเทียบ/แปลงมั่ว
จะเพี้ยน **+7 ชม.** หรือเกิด **infinite update loop**

แบ่ง timestamp เป็น **2 ประเภท ที่ต้องจัดการคนละแบบ:**

### A. Bookkeeping timestamp — `CreatedAt`, `UpdatedAt`, `SyncedAt`
- เป็น **UTC จริงทั้งสองฝั่ง** (เวลาเครื่อง/เซิร์ฟเวอร์)
- ข้ามฝั่ง = **ต้อง convert tz**: cloud UTC → local (เช่น Asia/Bangkok) ตอนเขียนลง SQL,
  และ local → UTC ตอนส่งขึ้น cloud
```python
def to_sql_naive_local(value, APP_TZ):
    """cloud ISO/UTC → naive local datetime (เก็บลง DATETIME2)"""
    dt = parse_iso(value)                      # "2026-05-28T20:17:10+00:00"
    return dt.astimezone(APP_TZ).replace(tzinfo=None)   # → 2026-05-29 03:17:10
```

### B. Business datetime — `IssueDateTime`, `ScanDateTime`, `TimeCancel`, ...
- เก็บเป็น **wall-clock literal เหมือนกันทั้งสองฝั่ง** — cloud มี suffix `+00:00`
  **แต่ตัวเลขคือเวลา local อยู่แล้ว** (ไม่ใช่ UTC จริง)
- ข้ามฝั่ง = **ห้าม convert tz** — แค่ **ตัด offset ทิ้ง** เก็บ digit ตรง ๆ
```python
def to_sql_wallclock_literal(value):
    """cloud "2026-05-28T12:59:00+00:00" → naive 2026-05-28 12:59:00 (ไม่ convert)"""
    text = re.sub(r"([+-]\d{2}(:?\d{2})?|Z)$", "", str(value))   # ตัด offset
    text = re.sub(r"\.\d+$", "", text).replace("T", " ").strip() # ตัด micro
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
```
> เขียนขึ้น cloud: ส่ง business datetime เป็น **string naive** (ไม่มี offset) เพื่อให้ Postgres
> เก็บ digit เดิมเป็น literal — ถ้าส่งเป็น datetime object แล้วโค้ดเผลอแปลง UTC จะเพี้ยน

### ทำไมต้องแยก — ถ้าทำผิด
- เอา business datetime ไป `astimezone` (เหมือน bookkeeping) → **เพี้ยน +7 ชม.**
- เทียบ business datetime แบบ normalize-เป็น-UTC → SQL `12:59` ≠ cloud `12:59+00` →
  เห็นเป็น "ต่างกัน" ตลอด → **UPDATE วนไม่จบ (infinite loop)**

### กฎเทียบค่า (`compare_value`) — กัน loop
ตอนเช็คว่า row "เปลี่ยนจริงไหม" ให้ normalize **business datetime เป็น wall-clock literal ทั้ง 2 ฝั่ง**
(ตัด tz + micro) ห้าม normalize เป็น UTC; ส่วน bookkeeping ไม่ต้องอยู่ในชุดเทียบ diff (ดูข้อ 4)

---

## 3. อัลกอริทึม Phase 1 / Phase 2

**Phase 1 — push SQL → Cloud**
1. ดึง row pending: `WHERE SyncedAt IS NULL OR UpdatedAt > SyncedAt`
2. upsert ขึ้น cloud ด้วย `on_conflict=RowUUID` (merge-duplicates)
3. mark `SyncedAt = now()` ฝั่ง SQL — **ห้าม bump `UpdatedAt`** (ใช้ trigger skip-flag, ข้อ 4)

**Phase 2 — pull Cloud → SQL**
1. โหลด RowUUID + compare columns ของ SQL ที่มีอยู่ (เป็น map keyed by RowUUID)
2. ดึง row จาก cloud (scope ด้วย `SourceStore`/owner), แยกเป็น:
   - **missing** (RowUUID ไม่มีใน SQL) → INSERT
   - **changed** (มีใน SQL + ค่าต่าง + cloud ไม่เก่ากว่า) → UPDATE
   - **stale** (มีใน SQL + ค่าต่าง + **SQL UpdatedAt ใหม่กว่า**) → ข้าม (ให้ Phase 1 รอบหน้าดันขึ้นแทน)
3. หลัง INSERT/UPDATE → mark `SyncedAt` ทั้ง SQL และ cloud เพื่อปิด loop

> **ลด egress:** ดึง cloud แบบ two-phase — probe เฉพาะ `RowUUID,UpdatedAt` (เบา) ก่อน
> แล้ว full-fetch เฉพาะ row ที่ขาด/ใหม่กว่า อย่า full-fetch ทุก row ทุกรอบ

---

## 4. LWW tie-break + Trigger skip-flag

### Tie-break ที่ความละเอียดวินาที
`DATETIME2(0)` ตัดเหลือวินาที → แก้ row เดียวกันคนละฝั่งในวินาทีเดียวกัน → `UpdatedAt` เท่ากันพอดี
→ ต้องเลือกผู้ชนะแบบ deterministic ปกติให้ **SQL local ชนะ** (primary store):
```python
def sql_updated_at_newer(cloud_row, sql_row) -> bool:
    sb = to_sql_naive_local(cloud_row["UpdatedAt"], APP_TZ)
    ms = sql_row["_UpdatedAt"]
    return ms >= sb     # >= : เท่ากัน = local ชนะ → ไม่ pull ทับ (กัน silent data loss)
```

### Trigger ตั้ง UpdatedAt อัตโนมัติ + skip-flag
ตั้ง `AFTER UPDATE` trigger ให้ `UpdatedAt = SYSDATETIME()` ทุกครั้งที่แก้ row **เว้นแต่** session-flag
สั่งข้าม — sync เขียน UpdatedAt จาก cloud (เวลาแก้จริง) เองและต้องกัน trigger ทับ:
```sql
CREATE OR ALTER TRIGGER dbo.TR_<T>_UpdatedAt ON dbo.<T> AFTER UPDATE AS
BEGIN
  SET NOCOUNT ON;
  IF TRY_CAST(SESSION_CONTEXT(N'SkipUpdatedAt') AS bit) = 1 RETURN;
  IF TRIGGER_NESTLEVEL() > 1 RETURN;
  UPDATE t SET UpdatedAt = SYSDATETIME()
  FROM dbo.<T> t JOIN inserted i ON t.RUNKey = i.RUNKey;
END;
```
ก่อน mark-synced / pull-UPDATE: `EXEC sp_set_session_context @key=N'SkipUpdatedAt', @value=1`
แล้วปิดเป็น NULL หลังเสร็จ (ใน `finally`)
> Trigger เป็น `AFTER UPDATE` เท่านั้น — INSERT ไม่ยิง trigger จึงเก็บ `UpdatedAt` จาก cloud ได้ครบ
> (ใช้เป็น provenance ของ LWW ข้ามเครื่อง)

### Cloud side ก็มี trigger ตั้ง UpdatedAt — ต้องกันเด้งตอน patch เฉพาะ SyncedAt
ถ้า cloud (Postgres) ก็มี trigger `set_updated_at()` ที่เด้ง `UpdatedAt = now()` ทุก UPDATE
→ ตอน Phase 1 push mark `SyncedAt` ฝั่ง cloud จะไป **bump UpdatedAt ของ cloud ด้วย** →
รอบ pull ถัดไปเห็น cloud ใหม่กว่า → **pull ทับ loop** (อาการเดียวกับฝั่ง SQL แต่กลับทิศ)
Postgres ใช้ session-context ลำบาก — ใช้วิธี **เทียบ row ลบคอลัมน์ SyncedAt ออก** แทน:
ถ้า diff มีแค่ `SyncedAt` ก็ `return new` โดยไม่แตะ `UpdatedAt`
```sql
create or replace function public.set_updated_at() returns trigger language plpgsql as $$
begin
  if new."SyncedAt" is distinct from old."SyncedAt"
     and to_jsonb(new) - 'SyncedAt' = to_jsonb(old) - 'SyncedAt' then
    return new;                       -- patch เฉพาะ SyncedAt → ไม่ bump UpdatedAt
  end if;
  new."UpdatedAt" = now();
  return new;
end; $$;
```
> กฎรวม: **ทุกฝั่งที่ auto-set UpdatedAt ต้องมีทางข้ามตอน sync เขียน SyncedAt/UpdatedAt เอง** —
> SQL ใช้ session skip-flag, cloud ใช้ compare-row-minus-SyncedAt

---

## 5. SyncLog — audit ทุกจ๊อบ

ตารางบันทึกผลแต่ละรอบ sync (ดู running/success/partial/error + จำนวน row + error):
```sql
CREATE TABLE dbo.SyncLog (
  SyncLogID    BIGINT IDENTITY(1,1) PRIMARY KEY,
  MachineCode  NVARCHAR(64)  NOT NULL,
  Direction    NVARCHAR(64)  NOT NULL,   -- mssql_to_supabase / supabase_to_mssql_local / merge
  StartedAt    DATETIME2(0)  NOT NULL DEFAULT SYSDATETIME(),
  FinishedAt   DATETIME2(0)  NULL,
  Status       NVARCHAR(32)  NOT NULL,   -- running → success | partial | error
  RowsRead     INT           NOT NULL DEFAULT 0,
  RowsSynced   INT           NOT NULL DEFAULT 0,
  ErrorMessage NVARCHAR(MAX) NULL
);
```
รูปแบบใช้: insert สถานะ `running` ตอนเริ่ม → update `FinishedAt`/`Status`/counts ตอนจบ
(`error` ถ้า fail หมด, `partial` ถ้า fail บางตาราง, ไม่งั้น `success`)

---

## 6. Checklist ก่อนปล่อยใช้งานจริง

- [ ] `RowUUID` gen **ครั้งเดียว** แชร์ทุก backend + UNIQUE index ทั้ง 2 ฝั่ง
- [ ] แยก timestamp เป็น bookkeeping (convert tz) vs business (wall-clock literal) ชัดเจน
- [ ] `compare_value` normalize business datetime เป็น wall-clock — **ทดสอบว่าไม่เกิด UPDATE loop**
- [ ] dry-run (apply=False) แสดง pending count ก่อนเขียนจริงเสมอ
- [ ] tie-break เลือกผู้ชนะชัด (แนะนำ local ชนะตอนเวลาเท่ากัน)
- [ ] trigger skip-flag ครอบทุกจุดที่ sync เขียน UpdatedAt/SyncedAt เอง
- [ ] Phase 2 ไม่ทับ row ที่ SQL ใหม่กว่า (stale → ข้าม)
- [ ] SyncLog เขียนครบทุกจ๊อบ + two-phase fetch ลด egress

> เรื่อง **ตรวจสอบ/แก้ความขัดแย้ง** (split-brain, RowUUID/business-key ชน, stale) → ใช้ skill `sync-fix`
