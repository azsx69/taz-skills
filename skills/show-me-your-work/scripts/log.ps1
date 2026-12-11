# Append a well-formed row to a show-me-your-work decision log (TSV).
# Usage: log.ps1 <logfile> <phase> <decision> <why> <evidence> <result>
# PowerShell twin of log.sh. Keep the two in step.
# Reads $args and declares no parameters, for two reasons. A cell that
# starts with "-" must not bind as a parameter name, and a missing
# Mandatory parameter would open a prompt and hang an unattended run.
if ($args.Count -ne 6) {
    [Console]::Error.WriteLine('usage: log.ps1 <logfile> <phase> <decision> <why> <evidence> <result>')
    exit 1
}
$LogFile, $Phase, $Decision, $Why, $Evidence, $Result = $args | ForEach-Object { [string]$_ }
$ErrorActionPreference = 'Stop'
# .NET file calls resolve a relative path against the process directory, not
# the PowerShell location. Make the path absolute first.
$LogFile = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($LogFile)

$dir = Split-Path -Parent $LogFile
if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }

# Cells stay on one line. A cell a spreadsheet would read as a formula
# (=, +, -, @) gets a leading single quote, because evidence can come from
# text the agent did not write.
function Format-Cell([string]$Value) {
    $v = $Value -replace "[`t`r`n]", ' '
    if ($v -match '^[=+\-@]') { "'" + $v } else { $v }
}

$utf8 = New-Object System.Text.UTF8Encoding($false)
if (-not (Test-Path $LogFile) -or (Get-Item $LogFile).Length -eq 0) {
    [System.IO.File]::AppendAllText($LogFile, "ts`tphase`tdecision`twhy`tevidence`tresult`n", $utf8)
}
$ts = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
$cells = @($ts) + (@($Phase, $Decision, $Why, $Evidence, $Result) | ForEach-Object { Format-Cell $_ })
[System.IO.File]::AppendAllText($LogFile, (($cells -join "`t") + "`n"), $utf8)
