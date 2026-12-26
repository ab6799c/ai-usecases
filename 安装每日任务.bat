@echo off
rem AI用例库 - 一键创建 Windows 计划任务（每天 08:00 自动重建站点）
echo 正在创建计划任务 AIHubDailyUpdate ...
schtasks /create /tn "AIHubDailyUpdate" /tr "C:\Users\admin\.workbuddy\binaries\python\versions\3.13.12\python.exe C:\Users\admin\WorkBuddy\Claw\aihub\scripts\daily_update.py" /sc daily /st 08:00 /f
if %errorlevel%==0 goto ok
echo 创建失败：请右键以管理员身份运行本脚本，或检查上面的命令。
pause
exit /b 1
:ok
echo 创建成功！每天 08:00 会自动重建站点。
echo 如需删除任务，执行：schtasks /delete /tn AIHubDailyUpdate /f
pause