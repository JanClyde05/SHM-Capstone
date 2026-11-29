@echo off
setlocal enabledelayedexpansion
title SPAN - build and install over USB
echo ===============================================================================
echo   SPAN  -  field companion for the SHM capstone node
echo   Builds the debug APK and installs it on the phone connected by USB.
echo ===============================================================================
echo.
cd /d "%~dp0"

REM 1. adb
set "ADB_BIN="
if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" set "ADB_BIN=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
if "%ADB_BIN%"=="" (
    where.exe adb >nul 2>nul
    if not errorlevel 1 set "ADB_BIN=adb"
)
if "%ADB_BIN%"=="" (
    echo [ERROR] adb was not found. Install Android platform-tools: winget install Google.PlatformTools
    pause
    exit /b 1
)
echo [OK] adb: %ADB_BIN%

REM 2. Java 17
if "%JAVA_HOME%"=="" (
    where.exe java >nul 2>nul
    if errorlevel 1 (
        echo [ERROR] Java 17 was not found. Install a JDK 17 and set JAVA_HOME.
        pause
        exit /b 1
    )
) else (
    set "PATH=%JAVA_HOME%\bin;%PATH%"
)
echo [OK] Java: %JAVA_HOME%

REM 3. Android SDK
if exist "%LOCALAPPDATA%\Android\Sdk" (
    set "ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk"
    set "ANDROID_SDK_ROOT=%LOCALAPPDATA%\Android\Sdk"
    echo [OK] Android SDK: %LOCALAPPDATA%\Android\Sdk
) else (
    echo [ERROR] The Android SDK was not found in %LOCALAPPDATA%\Android\Sdk
    pause
    exit /b 1
)

REM 4. build
echo.
echo [BUILD] gradlew assembleDebug ...
call gradlew.bat assembleDebug
if errorlevel 1 (
    echo [ERROR] The build failed. Read the messages above.
    pause
    exit /b 1
)
set "APK=%~dp0app\build\outputs\apk\debug\app-debug.apk"
if not exist "%APK%" (
    echo [ERROR] The APK was not produced: %APK%
    pause
    exit /b 1
)
echo [OK] Built %APK%

REM 5. phone
echo.
echo [PHONE] Looking for a phone with USB debugging on ...
"%ADB_BIN%" devices | findstr /R "device$" >nul
if errorlevel 1 (
    "%ADB_BIN%" devices | findstr /I "unauthorized" >nul
    if not errorlevel 1 (
        echo [ATTENTION] The phone is connected but has not allowed this computer.
        echo             Unlock it, tick "Always allow from this computer" and tap Allow, then run this file again.
    ) else (
        echo [ATTENTION] No phone found. Switch on Developer options, then USB debugging, connect the cable
        echo             and choose "File transfer". The APK is ready at:
        echo             %APK%
    )
    pause
    exit /b 1
)
"%ADB_BIN%" install -r "%APK%"
if errorlevel 1 (
    echo [ERROR] adb could not install the APK.
    pause
    exit /b 1
)
"%ADB_BIN%" shell am start -n com.shmcapstone.span/.MainActivity
echo.
echo [DONE] SPAN is installed and open on the phone.
pause
