@echo off
setlocal
cd /d "%~dp0"

echo ===================================================
echo   Starting LEXORA Legal Intelligence Platform...
echo ===================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo [Setup] Creating Python virtual environment...
    py -3.12 -m venv venv 2>nul || python -m venv venv
    if errorlevel 1 (
        echo [Error] Python 3.12+ is required. Install from https://www.python.org/downloads/
        pause
        exit /b 1
    )
    echo [Setup] Installing backend dependencies...
    .\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
)

if not exist "frontend\node_modules" (
    echo [Setup] Installing frontend dependencies...
    pushd frontend
    call npm install
    popd
)

echo [Setup] Initializing database and Demo Account...
set PYTHONPATH=backend
.\venv\Scripts\python.exe -m app.core.init_db

echo 1. Starting Backend API on http://127.0.0.1:8000 ...
start "LEXORA Backend API" cmd /k "cd /d ""%~dp0"" && set PYTHONPATH=backend && .\venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload"

echo 2. Waiting for backend initialization...
timeout /t 3 /nobreak >nul

echo 3. Starting Frontend Web Application on http://localhost:3000 ...
start "LEXORA Frontend Web App" cmd /k "cd /d ""%~dp0frontend"" && npm run dev"

echo 4. Opening LEXORA in your browser...
timeout /t 3 /nobreak >nul
start "" "http://localhost:3000"

echo.
echo ===================================================
echo   LEXORA is running!
echo   Website:      http://localhost:3000
echo   Backend Docs: http://127.0.0.1:8000/docs
echo ===================================================
