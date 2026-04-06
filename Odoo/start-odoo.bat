@echo off
echo ==========================================
echo   Gold Tier AI Employee — Odoo 17 Setup
echo ==========================================
echo.
cd /d %~dp0

echo [1/3] Checking Docker...
docker --version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Docker not found. Please open Docker Desktop first.
    pause
    exit /b 1
)

echo.
echo [2/3] Pulling images (postgres:15 + odoo:17)...
docker compose pull

echo.
echo [3/3] Starting containers...
docker compose up -d

echo.
echo Waiting 10 seconds for containers to start...
timeout /t 10 /nobreak > nul

echo.
echo ===========================================
docker compose ps
echo.
echo Odoo is available at: http://localhost:8069
echo Database : odoo
echo Username : admin
echo Password : admin
echo ===========================================
pause
