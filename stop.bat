@echo off
chcp 65001 >nul

echo ========================================
echo    InterviewHub 停止脚本
echo ========================================
echo.

echo [信息] 正在停止服务...

REM 停止 Python 后端
taskkill //F //FI "WINDOWTITLE eq InterviewHub Backend*" 2>nul
taskkill //F //FI "IMAGENAME eq python.exe" //FI "WINDOWTITLE eq *uvicorn*" 2>nul

REM 停止 Node 前端
taskkill //F //FI "WINDOWTITLE eq InterviewHub Frontend*" 2>nul

echo.
echo [信息] 服务已停止
echo ========================================
echo.

pause
