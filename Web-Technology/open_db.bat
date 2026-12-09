@echo off
title Rent and Wear - Interactive Database Prompt
cls
cd /d "%~dp0"

echo ===============================================================
echo       RENT AND WEAR - DATABASE TERMINAL PROMPT (WINDOWS)
echo ===============================================================
echo.
echo Launching Interactive SQL Console for rent_and_wear.db...
echo.
echo Built-in Quick Shortcuts:
echo   users        -^> View all registered users, roles and passwords
echo   rentals      -^> View all customer bookings
echo   schema       -^> View table definitions
echo   exit         -^> Quit prompt
echo.
echo Or type any standard SQL statement (e.g. SELECT * FROM users;)
echo ===============================================================
echo.

where java >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set "JAVA_CMD=java"
) else if exist "C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot\bin\java.exe" (
    set "JAVA_CMD=C:\Program Files\Eclipse Adoptium\jdk-21.0.12.101-hotspot\bin\java.exe"
) else (
    echo [ERROR] Java not found!
    pause
    exit /b 1
)

where sqlite3 >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo Using native sqlite3 CLI...
    sqlite3 rent_and_wear.db
) else (
    echo Native sqlite3 not in PATH, launching Java Universal DB Console...
    "%JAVA_CMD%" -cp ".;sqlite-jdbc.jar" DBConsole
)

echo.
echo DB session finished.
pause
