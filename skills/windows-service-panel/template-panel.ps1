# แผงควบคุม service — template
#
# วิธีใช้: คัดลอกไปไว้ที่รากของ workspace ตั้งชื่อ start.ps1 แล้วแก้เฉพาะ $services ข้างล่าง
# ⚠️ ต้องบันทึกเป็น UTF-8 with BOM ไม่งั้น PowerShell 5.1 อ่านภาษาไทยเพี้ยนจน parser แตก
#    $c = Get-Content $p -Raw -Encoding UTF8
#    [System.IO.File]::WriteAllText($p, $c, (New-Object System.Text.UTF8Encoding $true))

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$root = $PSScriptRoot
$logDir = Join-Path $root 'logs'
New-Item -ItemType Directory -Force $logDir | Out-Null

# ===== แก้เฉพาะส่วนนี้ =====
# dir = โฟลเดอร์ย่อยที่มี .venv    mod = โมดูลที่จะรันด้วย python -m
$services = @(
    @{ key = '1'; name = 'ชื่อ service ที่ 1'; dir = 'project-a'; mod = 'myapp.web'; port = 7860; ram = '~1 GB' }
    @{ key = '2'; name = 'ชื่อ service ที่ 2'; dir = 'project-a'; mod = 'myapp.api'; port = 8000; ram = '~1 GB' }
)
# ===========================

function Get-ServiceProcess($svc) {
    # หา process จาก command line ไม่ใช่ path เพราะ venv ของ uv ใช้ symlink
    # ทำให้ path ชี้ไป base Python จนแยกไม่ออกจาก Python ตัวอื่นของผู้ใช้
    $pattern = [regex]::Escape("-m $($svc.mod)")
    @(Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe' OR Name = 'python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -match $pattern })
}

function Test-Port([int]$port) {
    $null -ne (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
}

function Start-One($svc) {
    $dir = Join-Path $root $svc.dir
    $exe = Join-Path $dir '.venv\Scripts\pythonw.exe'
    if (-not (Test-Path $exe)) {
        Write-Host "   หา pythonw.exe ไม่เจอที่ $exe" -ForegroundColor Red
        return $false
    }
    # pythonw ไม่สร้างหน้าต่าง console แต่ต้อง redirect output ไม่งั้น buffer เต็มแล้วค้าง
    $out = Join-Path $logDir "$($svc.mod).log"
    $err = Join-Path $logDir "$($svc.mod).err.log"
    $env:PYTHONIOENCODING = 'utf-8'
    Start-Process -FilePath $exe -ArgumentList '-m', $svc.mod -WorkingDirectory $dir `
        -WindowStyle Hidden -RedirectStandardOutput $out -RedirectStandardError $err | Out-Null
    return $true
}

function Stop-One($svc) {
    # ปิดทุก process ที่ match — หนึ่ง service มักมี 2 ตัว (launcher + ตัวจริง)
    # ห่อ @() เพราะ return จาก function คลายอาร์เรย์สมาชิกเดียวออกเป็น object เดี่ยว
    $procs = @(Get-ServiceProcess $svc)
    if (-not $procs) { return 0 }
    foreach ($p in $procs) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
    return $procs.Count
}

function Wait-Port([int]$port, [int]$seconds, [bool]$wantUp) {
    for ($i = 0; $i -lt ($seconds * 2); $i++) {
        if ((Test-Port $port) -eq $wantUp) { return $true }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

while ($true) {
    Clear-Host
    Write-Host '=========================================================='
    Write-Host '   แผงควบคุม Service'
    Write-Host '=========================================================='
    Write-Host ''

    $running = @{}
    foreach ($s in $services) {
        # ต้องห่อ @() — PowerShell คลายอาร์เรย์สมาชิกเดียวตอน return จาก function
        # ทำให้ได้ object เดี่ยวที่ .Count เป็นค่าว่างใน PowerShell 5.1
        # service ที่มี process เดียวจะถูกมองว่าไม่ได้รันอยู่
        $isUp = @(Get-ServiceProcess $s).Count -gt 0
        $running[$s.key] = $isUp
        if ($isUp) {
            # process มีอยู่แต่พอร์ตยังไม่ listen = กำลังโหลด ไม่ใช่พัง
            $mark = if (Test-Port $s.port) { 'กำลังทำงาน' } else { 'กำลังโหลด...' }
            Write-Host ('   [{0}]  {1,-24} :{2}   {3}  ● {4}' -f $s.key, $s.name, $s.port, $s.ram, $mark) -ForegroundColor Green
        }
        else {
            Write-Host ('   [{0}]  {1,-24} :{2}   {3}  ○ ปิดอยู่' -f $s.key, $s.name, $s.port, $s.ram) -ForegroundColor DarkGray
        }
    }

    Write-Host ''
    Write-Host '   พิมพ์ตัวเลขเพื่อสลับเปิด/ปิด — ใส่หลายตัวได้ เช่น  12'
    Write-Host '   [A] เปิดทั้งหมด   [X] ปิดทั้งหมด   [L] ดู log   [R] รีเฟรช   [Q] ออก'
    Write-Host ''

    $pick = (Read-Host 'เลือก').Trim()

    if ($pick -match '^[Qq]$') { break }
    if ($pick -match '^[Rr]$') { continue }
    if (-not $pick) { continue }

    if ($pick -match '^[Ll]$') {
        # จำเป็นต้องมี เพราะ pythonw ไม่มี console ให้ดู error
        Write-Host ''
        foreach ($s in $services) {
            $err = Join-Path $logDir "$($s.mod).err.log"
            if ((Test-Path $err) -and (Get-Item $err).Length -gt 0) {
                Write-Host "--- $($s.name) : 12 บรรทัดท้ายของ log ---" -ForegroundColor Yellow
                Get-Content $err -Tail 12
                Write-Host ''
            }
        }
        Write-Host "log ทั้งหมดอยู่ที่ $logDir"
        Write-Host ''
        Read-Host 'กด Enter เพื่อกลับเมนู' | Out-Null
        continue
    }

    # A = เปิดที่ยังปิด, X = ปิดที่เปิดอยู่, ตัวเลข = สลับสถานะรายตัว
    $toStart = @()
    $toStop = @()
    if ($pick -match '^[Aa]$') {
        $toStart = $services | Where-Object { -not $running[$_.key] }
    }
    elseif ($pick -match '^[Xx]$') {
        $toStop = $services | Where-Object { $running[$_.key] }
    }
    else {
        foreach ($s in $services) {
            if ($pick -notlike "*$($s.key)*") { continue }
            if ($running[$s.key]) { $toStop += $s } else { $toStart += $s }
        }
        if (-not $toStart -and -not $toStop) {
            Write-Host ''
            Write-Host '   ไม่รู้จักคำสั่งนี้' -ForegroundColor Yellow
            Start-Sleep -Seconds 1
            continue
        }
    }

    Write-Host ''
    foreach ($s in $toStop) {
        $n = Stop-One $s
        Wait-Port $s.port 10 $false | Out-Null
        Write-Host "   ปิด $($s.name) แล้ว ($n process)" -ForegroundColor Yellow
    }
    foreach ($s in $toStart) {
        if (Test-Port $s.port) {
            Write-Host "   ข้าม $($s.name) — พอร์ต $($s.port) มีอย่างอื่นใช้อยู่" -ForegroundColor Yellow
            continue
        }
        if (-not (Start-One $s)) { continue }
        # รอจนพอร์ต listen จริงก่อนบอกว่าพร้อม ไม่งั้นผู้ใช้เปิดเบราว์เซอร์เจอ error
        Write-Host "   เปิด $($s.name) ..." -NoNewline
        if (Wait-Port $s.port 60 $true) {
            Write-Host " พร้อมแล้ว  http://127.0.0.1:$($s.port)" -ForegroundColor Green
        }
        else {
            Write-Host " ยังไม่ตอบใน 60 วินาที — กด [L] ดู log" -ForegroundColor Red
        }
    }

    Write-Host ''
    Write-Host '   service รันเบื้องหลัง ไม่มีหน้าต่าง CMD ค้าง — ปิดได้จากเมนูนี้'
    Write-Host ''
    Read-Host 'กด Enter เพื่อกลับเมนู' | Out-Null
}
