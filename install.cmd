@echo off
setlocal
chcp 65001 >nul
rem 从当前脚本的目录运行安装器，仅使用本机 Python。
where py.exe >nul 2>&1
if errorlevel 1 (
    python -X utf8 -B "%~dp0install.py" %*
) else (
    py -3 -X utf8 -B "%~dp0install.py" %*
)
set "result=%errorlevel%"
if not "%result%"=="0" echo 安装未完成，请检查 Python 3.11 或更新版本和上方提示。
if "%~1"=="" pause
exit /b %result%

