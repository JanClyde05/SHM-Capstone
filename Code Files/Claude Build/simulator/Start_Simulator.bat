@echo off
rem Opens the SHM node simulator in the default browser. It needs Python 3 (any recent version, no packages).
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 serve.py
  goto :done
)
where python >nul 2>nul
if %errorlevel%==0 (
  python serve.py
  goto :done
)
echo Python 3 was not found. Install it from python.org, or open index.html in this folder directly:
echo the Signal lab, the filter test and the circuit curves work from the file;
echo the node dashboard and the SPAN app pages need this small server.
start "" "%~dp0index.html"
:done
pause
