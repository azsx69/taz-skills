---
name: windows-service-panel
description: 'Use when a Windows project has local services (web UI, API, worker, dev server) that get started and stopped repeatedly — console windows piling up on screen, no way to tell what is running, "port already in use" errors, or needing one place to start and stop everything. Also use when writing any .bat or .ps1 script that contains Thai text. Trigger on: "แผงควบคุม service", "เปิดปิด service", "service control panel", "start stop local service", "ไม่ต้องเปิด CMD ค้าง", "รันเบื้องหลัง Windows", "pythonw", "port already in use", "หา process ที่ใช้ port", "ภาษาไทยใน bat", "bat encoding เพี้ยน", "ps1 ภาษาไทยพัง".'
---

# แผงควบคุม Service บน Windows

> รวม service ของโปรเจกต์ไว้ที่เมนูเดียว เปิด/ปิดได้ ไม่มีหน้าต่าง CMD ค้างเต็มจอ
> **กับดัก 7 ข้อในหัวข้อที่ 3 คือหัวใจ** — ทุกข้อเคยทำให้สคริปต์พังจริงมาแล้ว อ่านก่อนเขียนโค้ด

---

## 1. ใช้เมื่อไหร่

**ใช้เมื่อ:**
- โปรเจกต์มี service ตั้งแต่ 2 ตัวขึ้นไป (Gradio/FastAPI/worker/dev server) ที่ต้องเปิดปิดบ่อย
- หน้าต่าง CMD เปิดค้างเต็ม taskbar จนไม่รู้ว่าตัวไหนคืออะไร
- เจอ "port already in use" เพราะลืมว่าเปิดค้างไว้
- ต้องบอกคนอื่น (หรือตัวเองเดือนหน้า) ว่าเปิดระบบยังไง

**ไม่ต้องใช้เมื่อ:**
- มี service เดียวและเปิดนาน ๆ ครั้ง — `.bat` บรรทัดเดียวพอ
- ใช้ Docker Compose อยู่แล้ว — `docker compose up/down` ทำหน้าที่นี้แล้ว
- ต้องการให้รันตอนบูตโดยไม่ต้อง login — นั่นคืองานของ Windows Service จริง (NSSM/WinSW) ไม่ใช่ skill นี้

---

## 2. สถาปัตยกรรม 2 ชั้น

```
start.bat   (ASCII ล้วน)  ── เรียก ──>  start.ps1  (UTF-8 with BOM)
   ↑ ดับเบิลคลิกได้                        ↑ เมนู ภาษาไทย ตรรกะทั้งหมด
                                            │
                                            ├── เปิด: pythonw.exe + redirect log
                                            └── ปิด : หา process จาก command line
```

**ทำไมต้องแยก 2 ไฟล์** — `.bat` ดับเบิลคลิกได้แต่ใส่ภาษาไทยไม่ได้ (ข้อ 3.1)
ส่วน `.ps1` ใส่ภาษาไทยได้แต่ดับเบิลคลิกแล้วเปิด Notepad แทนที่จะรัน
เอาข้อดีทั้งคู่: `.bat` เป็น launcher บาง ๆ ภาษาอังกฤษ ตรรกะและ UI ภาษาไทยอยู่ใน `.ps1`

ไฟล์ template พร้อมใช้: `template-launcher.bat` และ `template-panel.ps1` ในโฟลเดอร์นี้

---

## 3. กับดัก 5 ข้อ (ทุกข้อเคยพังจริง) ⚠️

### 3.1 `.bat` ห้ามมีภาษาไทยเด็ดขาด

`cmd.exe` อ่านไฟล์ทีละ byte ด้วย legacy code page **ตั้งแต่ก่อน `chcp 65001` จะมีผล**
ตัวอักษรไทยเป็น multi-byte จึงทำให้ parser แตก บรรทัด `echo` และ `REM` ภาษาไทย
กลายเป็นคำสั่งผิด ๆ เต็มจอ (โปรแกรมมักยังรันได้ แต่ error รกจนหา log จริงไม่เจอ)

```
'ื่อหยุด' is not recognized as an internal or external command
```

**แก้:** `.bat` เป็น ASCII ล้วนเสมอ ย้ายข้อความไทยไป `.ps1`

### 3.2 `.ps1` ต้องมี UTF-8 BOM

Windows PowerShell 5.1 (`powershell.exe`) อ่านไฟล์ที่**ไม่มี BOM** เป็น ANSI
ภาษาไทยจึงเพี้ยนจน parser แตกด้วย error ที่ไม่เกี่ยวกับสาเหตุเลย:

```
Missing closing '}' in statement block or type definition.
```

PowerShell 7 (`pwsh`) อ่าน UTF-8 ได้เอง แต่ `.bat` ส่วนใหญ่เรียก `powershell` ตัวเก่า

**แก้:** เติม BOM ทุกครั้งหลังเขียน/แก้ไฟล์ (เครื่องมือส่วนใหญ่บันทึกเป็น UTF-8 **without** BOM)

```powershell
$p = 'D:\path\start.ps1'
$c = Get-Content $p -Raw -Encoding UTF8
[System.IO.File]::WriteAllText($p, $c, (New-Object System.Text.UTF8Encoding $true))
# ตรวจ: ต้องได้ 239,187,191
([System.IO.File]::ReadAllBytes($p)[0..2]) -join ','
```

### 3.3 `pythonw.exe` ต้อง redirect output ไม่งั้นค้าง

`pythonw.exe` ไม่สร้าง console เลย (ต่างจาก `python.exe` + `-WindowStyle Hidden` ที่ยังสร้างแต่ซ่อน)
แต่ stdout/stderr ไม่มีที่ไป **พอ buffer เต็ม process จะค้างนิ่ง** โดยไม่มี error ให้เห็น

**แก้:** redirect ลงไฟล์เสมอ และมีเมนูให้เปิดดู log ได้ เพราะไม่มี console แล้ว

```powershell
Start-Process -FilePath $pythonw -ArgumentList '-m', $module -WorkingDirectory $dir `
    -WindowStyle Hidden -RedirectStandardOutput $out -RedirectStandardError $err
```

### 3.4 หา process ด้วย **command line** ไม่ใช่ path

venv ที่สร้างด้วย `uv` (และ `python -m venv --symlinks`) ใช้ symlink ทำให้ `Get-Process` รายงาน path
เป็น `C:\Python312\pythonw.exe` **ไม่ใช่** path ใน venv — แยกไม่ออกจาก Python ตัวอื่นของผู้ใช้
ถ้าปิดตาม path มีโอกาสฆ่า process ที่ไม่เกี่ยวข้อง

**แก้:** match `-m <module>` จาก `CommandLine` ซึ่งไม่ซ้ำกับใคร

```powershell
$pattern = [regex]::Escape("-m $module")   # Escape เพราะ . ใน module เป็น wildcard ของ regex
@(Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe' OR Name = 'python.exe'" |
    Where-Object { $_.CommandLine -match $pattern })
```

### 3.5 args ต้องเป็น path เต็ม ไม่ใช่ relative

Windows เก็บ command line ตามที่ส่งไปตรง ๆ **working directory ไม่ปรากฏใน command line**
ถ้าตั้ง `-WorkingDirectory` แล้วส่ง args เป็น relative จะได้ command line ที่ไม่มีชื่อโปรเจกต์เลย

```
"C:\Program Files\nodejs\node.exe" node_modules\vite\bin\vite.js --host 127.0.0.1
```

หา process ด้วยชื่อโปรเจกต์ไม่เจอ → แผงมองไม่เห็น service ของตัวเอง → **ปิดไม่ได้**

**แก้:** ส่ง path เต็มใน args เสมอ

```powershell
args = @("$root\node_modules\vite\bin\vite.js", '--host', '127.0.0.1')
```

หลักเดียวกันใช้กับ uvicorn: ถ้าหลายโปรเจกต์รัน `app.main:app` พอร์ตเดียวกัน (เช่นสำเนา
production กับ dev) จะแยกไม่ออกเลย ให้ส่ง path เต็มของ cert หรือ `--app-dir` เข้าไปใน args
แล้วใช้ path นั้นเป็น pattern

### 3.6 `.Count` ของค่าที่ return จาก function เชื่อไม่ได้

PowerShell **คลายอาร์เรย์ที่มีสมาชิกเดียว** ตอน return จาก function แม้ในตัว function
จะห่อ `@()` ไว้แล้วก็ตาม ผลคือได้ object เดี่ยวที่ `.Count` เป็นค่าว่างใน PowerShell 5.1

อาการโหดตรงที่ service ที่มี **2 process ทำงานปกติ** แต่ service ที่มี **process เดียว**
(เช่น vite) ถูกมองว่าไม่ได้รันอยู่ — ดูเผิน ๆ เหมือนโค้ดถูก

```powershell
# ผิด — พังเฉพาะกรณีเจอ process เดียว
$isUp = (Get-ServiceProcess $s).Count -gt 0

# ถูก — ห่อ @() ที่ฝั่งผู้เรียกด้วย
$isUp = @(Get-ServiceProcess $s).Count -gt 0
```

**ทดสอบด้วย PowerShell 5.1 เสมอ** (`powershell` ไม่ใช่ `pwsh`) — PowerShell 7 ให้ผลต่างกัน
ในเคสนี้ ทดสอบด้วย 7 อย่างเดียวจะไม่เจอบั๊ก

### 3.7 หนึ่ง service มักมี 2 process

launcher ของ venv (`.venv\Scripts\pythonw.exe`) spawn ตัวจริงอีกที ปิดแค่ตัวที่ถือพอร์ต
อีกตัวจะค้างเป็น zombie และอาจยึดพอร์ตต่อ

**แก้:** ปิด**ทุก** process ที่ match pattern แล้วรอจนพอร์ตว่างจริงก่อนรายงานผล

```powershell
foreach ($p in $procs) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
```

---

## 4. Quick reference

| ต้องการ | คำสั่ง |
|---|---|
| เช็คว่าพอร์ตมีคนใช้ไหม | `Get-NetTCPConnection -LocalPort 8000 -State Listen -EA SilentlyContinue` |
| ดูว่า PID ไหนถือพอร์ต | `(Get-NetTCPConnection -LocalPort 8000 -State Listen).OwningProcess` |
| ดู command line ของ PID | `(Get-CimInstance Win32_Process -Filter "ProcessId = 1234").CommandLine` |
| รันแบบไม่มี console | `Start-Process pythonw.exe -WindowStyle Hidden -RedirectStandardOutput ...` |
| เติม BOM | ดูข้อ 3.2 |
| ตรวจ syntax `.ps1` ไม่ต้องรัน | `[System.Management.Automation.PSParser]::Tokenize($code, [ref]$null)` |

---

## 5. วิธีปรับ template ไปใช้กับโปรเจกต์อื่น

1. คัดลอก `template-launcher.bat` → `start.bat` และ `template-panel.ps1` → `start.ps1` ไว้ที่ราก workspace
2. แก้เฉพาะ `$services` ใน `start.ps1` — หนึ่ง hashtable ต่อหนึ่ง service:

```powershell
$services = @(
    @{ key = '1'; name = 'ชื่อที่แสดงในเมนู'; dir = 'โฟลเดอร์ย่อย'; mod = 'python.module'; port = 8000; ram = '~1 GB' }
)
```

3. ถ้า service ไม่ใช่ Python ให้แก้ `Start-One` — หลักการเดิม: ไม่สร้าง console, redirect log,
   และหา process ด้วย command line ที่ระบุตัวตนได้ (เช่น `node server.js`)
4. **เติม BOM** ให้ `start.ps1` (ข้อ 3.2) — ถ้าข้ามขั้นนี้จะพังทันทีที่มีภาษาไทย

---

## 6. ตรวจก่อนบอกว่าเสร็จ

อย่าเชื่อว่า "น่าจะทำงาน" — ทั้ง 5 ข้อนี้เคยผ่านสายตาแล้วยังพัง

- [ ] รันเมนูจริงด้วย **`powershell` (5.1) ไม่ใช่ `pwsh`** เห็นภาษาไทยถูกต้อง ไม่มี error `is not recognized`
- [ ] เปิด service แล้ว `Get-NetTCPConnection` เห็นพอร์ตขึ้นจริง
- [ ] process ที่ได้เป็น `pythonw.exe` และ **ไม่มี**หน้าต่าง console โผล่
- [ ] **ดู command line ของ process ที่เปิดมา** — ต้องมีชื่อโปรเจกต์อยู่จริง ไม่ใช่ path แบบ relative
- [ ] **ทดสอบกับ service ที่มี process เดียวด้วย** — บั๊ก `.Count` (ข้อ 3.6) โผล่เฉพาะเคสนี้
- [ ] กลับมาดูเมนูอีกรอบหลังเปิด — ต้องขึ้นสถานะ "กำลังทำงาน" ไม่ใช่ "พอร์ตถูกใช้โดยโปรเซสอื่น"
- [ ] ปิดจากเมนูแล้วพอร์ตว่าง และไม่เหลือ process ค้าง (`Where-Object CommandLine -match` ได้ 0)
- [ ] ลองเปิดซ้ำตอนที่เปิดอยู่แล้ว — ต้องข้าม ไม่ใช่พังเพราะพอร์ตชน

---

## 7. Common mistakes

| ทำผิด | ผลที่ได้ | แก้ |
|---|---|---|
| ใส่ภาษาไทยใน `.bat` | error `is not recognized` เต็มจอ | ASCII ล้วน ย้ายไป `.ps1` |
| ลืม BOM | `Missing closing '}'` ที่ไม่เกี่ยวกับวงเล็บ | เติม BOM (ข้อ 3.2) |
| ใช้ `python.exe` เพราะอยากเห็น log | หน้าต่างค้างเต็มจอ | `pythonw` + log file + เมนูดู log |
| `pythonw` แต่ไม่ redirect | service ค้างเงียบ ๆ ตอน buffer เต็ม | redirect ทั้ง stdout และ stderr |
| ปิด process ตาม path | ฆ่า Python ตัวอื่นของผู้ใช้ | match `-m <module>` จาก CommandLine |
| ปิดแค่ตัวที่ถือพอร์ต | เหลือ zombie ยึดพอร์ต | ปิดทุกตัวที่ match แล้วรอพอร์ตว่าง |
| รายงานว่าเปิดแล้วทันทีที่ spawn | ผู้ใช้เปิดเบราว์เซอร์เจอ error | รอจนพอร์ต listen จริงค่อยบอก |
| ส่ง args เป็น relative path | command line ไม่มีชื่อโปรเจกต์ หา process ไม่เจอ | ส่ง path เต็มเสมอ (ข้อ 3.5) |
| เชื่อ `.Count` ที่ return จาก function | service ที่มี process เดียวถูกมองว่าปิดอยู่ | ห่อ `@()` ที่ฝั่งผู้เรียก (ข้อ 3.6) |
| ทดสอบด้วย `pwsh` อย่างเดียว | บั๊กที่โผล่เฉพาะ PowerShell 5.1 หลุดรอด | ทดสอบด้วย `powershell` ด้วย |
