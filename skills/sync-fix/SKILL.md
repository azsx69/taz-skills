---
name: sync-fix
description: 'Detect and repair divergence in a bidirectional MSSQL↔Supabase (or any naive-SQL ↔ UTC-cloud) Last-Write-Wins sync. Use when a 2-way sync produces inconsistent or duplicated data — split-brain duplicates (same business key, different row), RowUUID-vs-business-key conflicts, stale rows, orphaned child records, or duplicate logs — and when you need read-only diagnostics before any mutation. Pairs with the merge-lww-sync skill. Trigger on: "แก้ไข sync", "ตรวจ sync", "reconcile", "split-brain", "Shape A", "Shape B", "sync conflict", "duplicate coupon", "RowUUID conflict", "stale sync", "orphan redeem".'
---

# แก้ไข Sync — ตรวจสอบและซ่อมความขัดแย้ง

> Skill สำหรับ **วินิจฉัยและซ่อม** ความขัดแย้งใน 2-way LWW sync (คู่กับ skill `merge-lww-sync`)
> **หลักเหล็ก: scan read-only ก่อนเสมอ** แล้วค่อย mutate — และทุกการแก้ต้องไม่ทำลายข้อมูลที่ลูกค้าถือใช้จริง

---

## 0. ลำดับการทำงาน (เสมอ)

1. **scan (read-only)** — หาคู่ที่ขัดแย้ง แสดงให้ดูก่อน ไม่แตะข้อมูล
2. **ตัดสินใจว่าจะเก็บใบไหน** — กฎ: เก็บใบที่ **มี child record / ถูกใช้จริง** (ลูกค้าถือ)
3. **mutate เฉพาะใบที่ปลอดภัย** — ห้ามแก้ใบที่มี usage
4. **รัน merge รอบถัดไป** ให้ข้อมูลลู่เข้าหากัน

---

## 1. ข้อกำหนดเชิง constraint (ตัวชี้ขาดว่าความขัดแย้งจะเงียบหรือดัง)

ทั้ง SQL และ cloud ควรมี **UNIQUE index เหมือนกัน** ทุกตาราง:
- `UNIQUE(RowUUID)` — merge key
- `UNIQUE(<business_key>)` — เช่น CouponID / DocNo (identity ที่ลูกค้าเห็น)
- `UNIQUE(<ref>) WHERE Status NOT IN ('lost','cancel')` — partial unique กันออกซ้ำต่อใบ

constraint พวกนี้เปลี่ยน "ความเงียบ" ของ conflict — ดูข้อ 2

---

## 2. Taxonomy ของความขัดแย้ง

### Shape A — RowUUID **ต่าง** + business key **ต่าง** (ref เดียวกัน)
- เกิดจาก: gen ทั้ง RowUUID และ business key แยกต่อ backend → 2 row อิสระ
- merge ผูกด้วย RowUUID → มองเป็นคนละ row → พยายาม **INSERT ข้ามฝั่ง** → ชน
  **UNIQUE(ref)** ปลายทาง → **error มองเห็น** (ไม่เงียบ) ✅
- ซ่อม: scan หา ref ที่ทั้ง 2 ฝั่งมีแต่ business key ต่าง → cancel ใบซ้ำ
  (`Status='Cancel'` + ล้าง ref) เฉพาะใบที่ยังไม่ถูกใช้ → merge เดินต่อได้

### Shape B — RowUUID **ตรง** + business key **ต่าง** ⚠️ อันตราย เงียบ
- เกิดจาก: gen RowUUID ครั้งเดียว (แชร์) แต่ gen business key 2 รอบต่อ backend
- merge เจอ RowUUID ตรง → **UPDATE in-place** → business key อยู่ใน compare set →
  **เขียนทับเงียบ ๆ** ตาม LWW → child record (เช่น redeem) ที่อ้าง key เดิม กลายเป็น **orphan**
- constraint **จับไม่ได้**: RowUUID เท่าเดิม, ref อยู่ row เดียวกัน, key ใหม่ไม่มีเป็น row อื่น → ไม่ชนเลย
- **guard (สำคัญสุด):** ใน merge ทั้ง push และ pull — ถ้า RowUUID ตรงแต่ business key ต่าง
  → **ข้าม + log/alert + นับ** แทน UPDATE; คง row ไว้ pending (ไม่ mark synced) เพื่อ re-alert
- ระวัง: หลัง cancel ใบหนึ่งของ Shape B (bump UpdatedAt, **ไม่แตะ RowUUID**) → merge รอบถัดไปอาจ
  propagate สถานะ cancel ข้าม RowUUID เดียวกันไปอีกฝั่ง → **ต้อง re-assign RowUUID ใหม่** ให้ใบที่ cancel
  เพื่อตัด link ก่อนปล่อย merge

### Stale — มีทั้ง 2 ฝั่ง + ค่าต่าง + **SQL ใหม่กว่า**
- ไม่ใช่ bug — merge ต้อง **ข้าม** (อย่า pull cloud เก่ามาทับ local ใหม่) แล้วให้ push ดันขึ้นแทน
- ถ้าเจอ `stale skipped` เยอะ = ข้อมูล local ค้างไม่ขึ้น cloud → ตรวจว่าทำไม push ไม่ทำงาน

### Duplicate child log (เช่น redeem ซ้ำ)
- **นิยาม "ซ้ำ" = business tuple** (parent_key + amount + ชุด datetime เช่น CouponID+Coupon_Use+ScanDateTime+IssueDateTime)
  **ไม่ใช่** RowUUID/surrogate key — เพราะ key พวกนั้น gen ใหม่ทุก insert → UNIQUE index **จับซ้ำชนิดนี้ไม่ได้**
- **ห้าม DELETE** ในระบบ sync — ต้อง **neutralize** (set amount = 0) + `SyncedAt = NULL` ให้ merge รอบหน้าดันการแก้ขึ้นอีกฝั่งเอง
- **neutralize child อย่างเดียวไม่พอ:** parent (Balance/Status) ไม่ recompute เองตอนแก้ child และถ้า Status ค้าง
  `ใช้แล้ว` แอปอาจ override balance = 0 → ต้อง **recompute parent จาก SUM(child) ใหม่** ด้วย (+ `SyncedAt = NULL`)
- **ลำดับสำคัญ:** snapshot ชุด parent_key ที่กระทบ **ก่อน** neutralize — พอ set amount = 0 แล้ว tuple ไม่ซ้ำอีก จะหา affected set ไม่เจอ
- recompute parent ต้อง **ข้ามสถานะ audit** (`cancel`/`หาย`/`lost`/`void`) ไม่ทับ
- ซ่อมฝั่ง master (SQL) ฝั่งเดียวพอ — ปล่อยให้ sync ดันทั้ง row child (amount=0) และ row parent (recompute แล้ว) ขึ้น cloud

---

## 3. Pattern เครื่องมือ scan (read-only)

```python
def scan_shape_b():
    # ต่อ business table: build map RowUUID(upper) -> business_key ทั้ง SQL และ cloud
    # หา RowUUID ที่อยู่ทั้ง 2 ฝั่ง แต่ business_key ต่าง → conflict
    # คืน {ok, conflicts:[{row_uuid, sql:{...}, cloud:{...}}], count, errors}
    ...
def scan_ref_conflicts():
    # หา ref ที่ทั้ง 2 ฝั่งมี แต่ business_key ต่าง (Shape A) + แนะนำใบที่เก็บจาก usage
    ...
```
- ทำเป็น **endpoint/หน้า admin แยก** (ปุ่ม scan + ตารางผล, ไม่มีปุ่มแก้อัตโนมัติ) และ **CLI** ที่เรียก logic เดียวกัน
- จำกัด egress: scan ดึงเฉพาะคอลัมน์ที่ต้องใช้ (RowUUID, key, status, ref) ไม่ดึง full row

---

## 4. Pattern เครื่องมือซ่อม (mutation)

- **cancel ใบซ้ำ:** `Status='Cancel'` + ล้าง ref + เก็บ ref เดิมใน Remark — **บล็อกถ้าใบนั้นมี usage**
- **break RowUUID link (Shape B):** assign `RowUUID = NEWID()` ให้ใบที่ cancel ก่อนปล่อย merge
- **recompute parent จาก child:** Balance/Status ของเอกสารแม่ = f(SUM(child)) — **ข้าม**สถานะ audit
  (`lost`/`cancel`) ไม่ทับ
- ทุก mutation เขียน `UpdatedAt` (ให้ merge รอบถัดไปกระจายผลถูกทาง) + log

---

## 5. Checklist วินิจฉัย

- [ ] scan read-only ก่อน — เห็นจำนวน conflict แต่ละชนิดก่อนแตะข้อมูล
- [ ] แยก Shape A (ดัง, constraint จับ) กับ Shape B (เงียบ, ต้อง guard) ให้ออก
- [ ] merge มี guard "RowUUID ตรง + key ต่าง → ข้าม + alert" ทั้ง 2 ทิศ
- [ ] เก็บใบที่มี usage เสมอ; ห้าม cancel ใบที่ลูกค้าถือใช้จริง
- [ ] Shape B: re-assign RowUUID ใหม่ตัด link ก่อน merge
- [ ] หลังซ่อม → รัน dry-run merge ดูว่า conflict เหลือ 0 และไม่มี orphan
- [ ] เช็ก SyncLog/alert ว่าไม่มี `couponid_conflict`/error ค้าง
