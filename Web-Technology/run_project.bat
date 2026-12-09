@echo off
setlocal EnableDelayedExpansion

:: 1. Force working directory to the folder containing this batch script
cd /d "%~dp0"

title Rent and Wear - Server Launcher
cls

echo ====================================================================
echo             RENT AND WEAR - COMPLETE SYSTEM LAUNCHER
echo ====================================================================
echo.

:: 2. Free port 8080 if an existing zombie instance is lingering
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8080 ^| findstr LISTENING 2^>nul') do (
    taskkill /F /PID %%a >nul 2>&1
)

:: 3. Find Java runtime
set "JAVACMD=java"
where java >nul 2>&1
if %ERRORLEVEL% neq 0 (
    if exist "C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot\bin\java.exe" (
        set "JAVACMD=C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot\bin\java.exe"
    ) else if exist "C:\Program Files\Java\jdk*\bin\java.exe" (
        for /d %%D in ("C:\Program Files\Java\jdk*") do (
            if exist "%%~D\bin\java.exe" set "JAVACMD=%%~D\bin\java.exe"
        )
    ) else (
        echo [ERROR] Java could not be located on your computer!
        echo Please ensure Java is installed.
        echo.
        pause
        exit /b 1
    )
)

echo [OK] Using Java runtime: "%JAVACMD%"
echo.

:: 4. Launch dedicated terminal for DB SQL queries in a NEW window
echo [1/3] Launching SQL Database Console in a new terminal window...
start "Rent and Wear - SQL Console" cmd /k "cd /d "%~dp0" && "%JAVACMD%" -cp ".;sqlite-jdbc.jar" DBConsole"

:: 5. Launch default web browser automatically
echo [2/3] Opening http://localhost:8080/index.html in your default browser...
start "" explorer "http://localhost:8080/index.html"

:: 6. Launch Java Web Server in this window
echo [3/3] Starting Web Server on http://localhost:8080 ...
echo.
echo ====================================================================
echo  Server is Running Live at: http://localhost:8080
echo  The SQL Database Terminal is open in the second window.
echo.
echo  Available Pages:
echo   - Home:           http://localhost:8080/index.html
echo   - Authentication: http://localhost:8080/auth.html
echo   - Clothing:       http://localhost:8080/clothing.html
echo   - Rent Form:      http://localhost:8080/rent.html
echo   - Admin Panel:    http://localhost:8080/rental?action=all
echo.
echo  Keep this terminal open while using the application.
echo  Press Ctrl + C anytime to stop the server.
echo ====================================================================
echo.

"%JAVACMD%" -cp ".;servlet-api.jar;sqlite-jdbc.jar" AppServer

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Server exited with code: %ERRORLEVEL%
)

echo.
echo Server window closed. Press any key to exit.
pause >nul
