@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在下载动力煤期货价格和汇率，约需半分钟……
python scripts\update_prices.py %*
if errorlevel 9009 py scripts\update_prices.py %*
pause
