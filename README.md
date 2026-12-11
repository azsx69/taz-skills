# taz-skills

Plugin สำหรับ Claude Code รวม skill 45 ตัวกับ agent 1 ตัว ใช้กับงานเขียนโค้ด งานทำความเข้าใจโค้ดเก่า งานตรวจผลก่อนส่ง และงาน sync ระหว่าง SQL Server กับ Supabase

## ติดตั้ง

พิมพ์ใน Claude Code:

```
/plugin marketplace add azsx69/taz-skills
/plugin install taz-skills@taz-skills
```

หรือสั่งจาก terminal:

```
claude plugin marketplace add azsx69/taz-skills
claude plugin install taz-skills@taz-skills
```

## อัปเดต

```
claude plugin marketplace update taz-skills
claude plugin update taz-skills@taz-skills
```

แล้วพิมพ์ `/reload-plugins` ใน session ที่เปิดอยู่

## วิธีเรียกใช้

skill แบ่งเป็นสองแบบ

- **Claude หยิบใช้เอง** เมื่องานตรงกับคำอธิบายของ skill มี 13 ตัว
- **พิมพ์เรียกเอง** ด้วย `/taz-skills:<ชื่อ>` เช่น `/taz-skills:why ทำไมฟังก์ชันนี้ข้าม row ที่ไม่มี RowUUID` มี 32 ตัว

### Claude หยิบใช้เอง

| skill | ใช้เมื่อ |
|---|---|
| `brainstorming` | ก่อนสร้าง feature หรือแก้พฤติกรรมของระบบ |
| `systematic-debugging` | เจอ bug, test ล้ม หรือพฤติกรรมที่ไม่คาดไว้ |
| `test-driven-development` | ทำ feature หรือแก้ bug ก่อนเขียนโค้ด |
| `verification-before-completion` | ก่อนบอกว่างานเสร็จ ก่อน commit |
| `writing-plans` | มี spec ของงานหลายขั้นตอน ก่อนแตะโค้ด |
| `writing-skills` | สร้างหรือแก้ skill |
| `code-review` | review การเปลี่ยนแปลงตั้งแต่จุดที่กำหนด |
| `domain-modeling` | คุยเรื่องคำศัพท์ของระบบ เขียน CONTEXT.md หรือ ADR |
| `grilling` | ต้องการให้ซักแผนหรือการตัดสินใจ |
| `secure-coding` | โค้ดที่แตะ login, SQL จาก input, password, สิทธิ์ |
| `merge-lww-sync` | ออกแบบ sync สองทางแบบ Last-Write-Wins |
| `sync-fix` | ตรวจและซ่อมข้อมูล sync ที่เพี้ยน |
| `windows-service-panel` | แผงเปิดปิด service บน Windows และสคริปต์ที่มีภาษาไทย |

### พิมพ์เรียกเอง

ทำความเข้าใจโค้ด

| คำสั่ง | ทำอะไร |
|---|---|
| `/taz-skills:why` | หาเหตุผลว่าทำไมโค้ดเป็นแบบนี้ จาก git history และเอกสาร |
| `/taz-skills:how` | อธิบายว่าระบบย่อยทำงานอย่างไร |
| `/taz-skills:teach` | สอนโค้ดส่วนหนึ่งจนเข้าใจพอจะแก้เองได้ |

ก่อนแก้ระบบ

| คำสั่ง | ทำอะไร |
|---|---|
| `/taz-skills:blast-radius` | ไล่ดูว่าการแก้จะกระทบอะไร และพิสูจน์ความเสี่ยงสูงสุดด้วยโค้ดที่รันได้ |
| `/taz-skills:arena` | ให้หลายโมเดลทำงานเดียวกัน แล้วเทียบและรวมผล |
| `/taz-skills:sharpen` | ลับ prompt หรือคำสั่งให้ชัดขึ้น |
| `/taz-skills:bro` | อธิบายเรื่องเดิมใหม่เป็นภาษาง่าย |

เรียนจากความผิดพลาด

| คำสั่ง | ทำอะไร |
|---|---|
| `/taz-skills:correct` | เปลี่ยนความผิดพลาดที่เกิดซ้ำให้เป็น test, constraint หรือ check ที่บังคับได้ |
| `/taz-skills:reflect` | ทบทวน session แล้วเสนอแก้ skill ที่ใช้ |
| `/taz-skills:show-me-your-work` | เก็บบันทึกการตัดสินใจเป็นไฟล์ TSV ให้ตรวจย้อนหลัง |
| `/taz-skills:benchmark-checklist` | ตรวจตัวเลข benchmark ก่อนเชื่อ มีส่วนของ SQL Server |
| `/taz-skills:automate-me` | อ่านสิ่งที่เราพิมพ์ในประวัติ Claude Code ของโปรเจกต์นี้ แล้วร่าง skill `<ชื่อเรา>-mode` |
| `/taz-skills:no-prose` | ตัดข้อความใน CLAUDE.md, rules และ skill ที่ไม่ได้ช่วยอะไร เปลี่ยนกฎที่ตรวจได้เป็น check แล้วทดสอบส่วนที่เหลือแบบปิดตา |

ทำความสะอาดและเขียน

| คำสั่ง | ทำอะไร |
|---|---|
| `/taz-skills:unslop` | ตัดสำนวนแบบ AI ออกจากข้อความ ทั้งอังกฤษและไทย |
| `/taz-skills:no-comments` | ลบคอมเมนต์ที่ไม่จำเป็นด้วย agent Comment Sicko |
| `/taz-skills:technical-writing` | มาตรฐานการเขียนเอกสารเทคนิค |
| `/taz-skills:typescript-best-practices` | มาตรฐาน TypeScript |
| `/taz-skills:create-verification-skill` | สร้าง skill สำหรับเปิดแอปและตรวจผลของ repo หนึ่ง |

หลักคิด (principle)

| คำสั่ง | หลัก |
|---|---|
| `/taz-skills:principle-fix-root-causes` | แก้ที่ต้นเหตุ ไม่เติม guard ครอบอาการ |
| `/taz-skills:principle-make-operations-idempotent` | สคริปต์และ job ต้องรันซ้ำได้โดยผลไม่เพี้ยน |
| `/taz-skills:principle-boundary-discipline` | ตรวจข้อมูลที่ขอบระบบ ข้างในเชื่อ type |
| `/taz-skills:principle-explain-the-number` | อธิบายที่มาของตัวเลขให้ได้ก่อนรายงาน |
| `/taz-skills:principle-separate-before-serializing-shared-state` | แยก state ของแต่ละฝ่ายก่อนจะคิดใส่ lock |
| `/taz-skills:principle-attack-the-premise` | แก้ไม่หายสองรอบ ให้สงสัยสมมติฐานตั้งต้น |
| `/taz-skills:principle-test-behavior-not-implementation` | test ตรวจพฤติกรรม ไม่ตรวจวิธีเขียน |
| `/taz-skills:principle-encode-lessons-in-structure` | กฎที่ถูกลืมซ้ำ ให้ทำเป็น check ไม่เขียนกำชับเพิ่ม |
| `/taz-skills:principle-type-system-discipline` | ออกแบบ type ให้สถานะที่ผิดเขียนไม่ได้ |

วางแผนและส่งงาน

| คำสั่ง | ทำอะไร |
|---|---|
| `/taz-skills:grill-with-docs` | ซักแผนแล้วบันทึกเป็น ADR และ glossary |
| `/taz-skills:to-spec` | แปลงบทสนทนาเป็น spec |
| `/taz-skills:to-tickets` | แตก spec เป็น ticket |
| `/taz-skills:implement` | ทำงานตาม spec หรือ ticket |
| `/taz-skills:setup-matt-pocock-skills` | ตั้งค่า repo สำหรับ skill กลุ่มนี้ |

## เรื่องที่ควรรู้

- principle 9 ข้อเป็นแบบพิมพ์เรียกเอง ถ้าต้องการให้ Claude หยิบเอง ให้ลบบรรทัด `disable-model-invocation: true` ใน `SKILL.md` ของข้อนั้น ผลทดสอบก่อนปล่อยพบว่าเมื่อเปิดครบทั้ง 9 ข้อ Claude เลือก `test-driven-development` น้อยลงมาก จึงปิดไว้เป็นค่าเริ่มต้น
- `correct` และ `no-comments` จะเสนอแผนแล้วรออนุมัติก่อนแก้โค้ด ถ้าต้องการให้แก้เลย ให้บอกไว้ในข้อความที่เรียก
- `no-comments` ไม่ลบคอมเมนต์ที่เป็นข้อบังคับ เช่น "keep identical to schema.sql" จนกว่าจะมี test หรือ check มาบังคับแทน และไม่ลบ `# noqa` หรือ `# type: ignore` ก่อนแก้สิ่งที่มันปิดไว้
- `blast-radius` และ `benchmark-checklist` ไม่รันอะไรบน production
- `automate-me` อ่านประวัติเฉพาะของโปรเจกต์ที่เปิดอยู่ ใช้เฉพาะข้อความที่เราพิมพ์เอง ไม่คัดลอกรหัสผ่าน ชื่อลูกค้า หรือชื่อ server ลง skill และบันทึก skill ไว้ที่ `~/.claude/skills/` โดยไม่ commit
- `no-prose` เสนอแผนแล้วรออนุมัติก่อนแก้ไฟล์ ไม่ลบกฎด้านความปลอดภัยจนกว่าจะมีโค้ดบังคับแทนจริง ขั้นทดสอบแบบปิดตาใช้ `claude -p` 9 ถึง 18 รอบ และจะบอกจำนวนก่อนรัน ข้อความใน `~/.claude/CLAUDE.md` ทดสอบด้วยวิธีนี้ไม่ได้ เพราะโหลดทุกรอบ
- `automate-me` และ `no-prose` มีสคริปต์ Python ในโฟลเดอร์ `scripts/` ต้องมี Python 3 ในเครื่อง
- `arena` และการ review รอบสองของ `show-me-your-work` ใช้โมเดลที่ Claude Code ของเครื่องนั้นมีให้ ไม่ต้องตั้งค่าเพิ่ม
- `show-me-your-work` มีสคริปต์สองตัว `scripts/log.sh` สำหรับ bash และ `scripts/log.ps1` สำหรับ PowerShell

## ที่มาและสัญญาอนุญาต

ใช้สัญญาอนุญาต MIT ดูไฟล์ `LICENSE`

skill หลายตัวดัดแปลงจากโครงการอื่นที่ใช้ MIT เช่นกัน คือ [pstack](https://github.com/backnotprop/pstack), [superpowers](https://github.com/obra/superpowers) และ [skills ของ Matt Pocock](https://github.com/mattpocock/skills) รายชื่อและข้อความสัญญาอนุญาตอยู่ใน `THIRD-PARTY-NOTICES.md`
