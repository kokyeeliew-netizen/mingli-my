@echo off
rem Install packages for mingli-my, then run the tests. Writes install_log.txt.
cd /d "%~dp0.."
set LOG=%~dp0install_log.txt
> "%LOG%" echo === install %date% %time% ===
echo [1/3] Installing Python packages... please wait
>> "%LOG%" echo --- pip install
python -m pip install -r requirements.txt pytest >> "%LOG%" 2>&1
>> "%LOG%" echo pip exit code: %errorlevel%
echo [2/3] Installing iztro for Zi Wei (npm)... please wait
>> "%LOG%" echo --- npm install
call npm install >> "%LOG%" 2>&1
>> "%LOG%" echo npm exit code: %errorlevel%
echo [3/3] Running tests...
>> "%LOG%" echo --- pytest
python -m pytest -q -p no:cacheprovider >> "%LOG%" 2>&1
>> "%LOG%" echo pytest exit code: %errorlevel%
>> "%LOG%" echo --- sample chart
set PYTHONIOENCODING=utf-8
python -m mingli code 19870305-0100-M-KualaLumpur --ziwei >> "%LOG%" 2>&1
>> "%LOG%" echo === end ===
echo.
echo Finished. Results saved in setup\install_log.txt
pause
