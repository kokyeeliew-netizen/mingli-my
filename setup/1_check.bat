@echo off
rem Check what is installed. Writes setup_log.txt next to this file.
cd /d "%~dp0"
> setup_log.txt echo === check %date% %time% ===
>> setup_log.txt echo --- where python
where python >> setup_log.txt 2>&1
>> setup_log.txt echo --- python --version
python --version >> setup_log.txt 2>&1
>> setup_log.txt echo --- py --version
py --version >> setup_log.txt 2>&1
>> setup_log.txt echo --- node --version
node --version >> setup_log.txt 2>&1
>> setup_log.txt echo --- npm --version
call npm --version >> setup_log.txt 2>&1
>> setup_log.txt echo --- winget --version
winget --version >> setup_log.txt 2>&1
>> setup_log.txt echo --- windows
ver >> setup_log.txt 2>&1
>> setup_log.txt echo === end ===
type setup_log.txt
echo.
echo Done. You can close this window.
pause
