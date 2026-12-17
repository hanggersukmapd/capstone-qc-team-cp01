@echo off
start "" /b cmd /c "taskkill /f /im pythonw.exe >nul 2>&1"
exit /b 0
