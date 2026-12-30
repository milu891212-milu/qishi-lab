@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ------------------------------------------------
echo   正在把最新版的棋士研究室送上網站...
echo   （只送程式；棋譜資料在 Firebase，不會動到）
echo ------------------------------------------------
echo.
git add -A
git commit -m "update qishi lab"
echo.
echo 抓別人改過的最新版...
git pull --rebase origin main
if errorlevel 1 goto conflict
git push -u origin main
if errorlevel 1 goto failed
echo.
echo ------------------------------------------------
echo   完成！網站大約 1 分鐘後會是最新版本。
echo   網址：https://milu891212-milu.github.io/qishi-lab/
goto end

:conflict
git rebase --abort >nul 2>&1
echo.
echo ------------------------------------------------
echo   沒有發布：抓最新版失敗，可能是兩個人改到同一個地方，或網路不通。
echo   你改的內容還在這台電腦，沒有不見。請把這個視窗截圖給 Claude 處理。
goto end

:failed
echo.
echo ------------------------------------------------
echo   發布失敗了，請把這個視窗截圖給 Claude 看一下。

:end
echo ------------------------------------------------
echo.
pause
