@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在从 UN Comtrade 下载天然原油进出口数据，约需 1-3 分钟……
python scripts\update_trade.py %*
if errorlevel 9009 py scripts\update_trade.py %*
pause
