@echo off
REM Launcher only - THIS FILE MUST STAY ASCII-ONLY.
REM cmd.exe parses .bat byte-by-byte using the legacy code page, before chcp
REM takes effect, so any Thai (or other multi-byte) text here breaks the parser.
REM All localized UI lives in the .ps1 instead.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
