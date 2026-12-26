@echo off
rem AI用例库 - 手动执行一次每日更新（重建站点）
set PYTHONIOENCODING=gbk
cd /d "%~dp0"
"C://Users//admin//.workbuddy//binaries//python//versions//3.13.12//python.exe" scripts\daily_update.py check
echo.
echo 执行完毕，站点已重新生成在 dist\ 目录。
pause
