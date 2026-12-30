@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 從完整版產生限制版（me\index.html）...
python -I "產生限制版.py"
echo.
echo 產生完成後，雙擊上一層的「更新棋士研究室網站.bat」發布。
pause
