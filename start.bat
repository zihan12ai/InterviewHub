@echo off

echo ========================================
echo    InterviewHub
echo ========================================
echo.

REM Start backend
echo Starting backend on port 8080...
start "Backend" /min .venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8080

REM Wait for backend
timeout /t 3 /nobreak >nul

REM Start frontend
echo Starting frontend on port 5173...
cd frontend
start "Frontend" npx vite --host 127.0.0.1 --port 5173
cd ..

timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo    InterviewHub is running!
echo ========================================
echo.
echo    Frontend: http://localhost:5173
echo    Backend:  http://localhost:8080
echo.
echo    Login password: admin123
echo.
echo    Close this window to stop services
echo ========================================
echo.

pause
