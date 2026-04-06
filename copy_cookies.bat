@echo off
echo Copying Chrome cookies for Gold AI Employee...

set SRC=%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network\Cookies
set DST=C:\Users\Saeed\OneDrive\Desktop\AI-Employee\Gold-AI-Employee\.claude\chrome_cookies.db

:: Close Chrome first
taskkill /F /IM chrome.exe /T >nul 2>&1
timeout /t 2 /nobreak >nul

:: Copy cookies
copy "%SRC%" "%DST%" /Y

if %ERRORLEVEL%==0 (
    echo SUCCESS: Cookies copied!
) else (
    echo FAILED: Could not copy cookies.
    echo Please close Chrome manually and run again.
)
pause
