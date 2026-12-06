@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在检查并更新进出口数据（7 天内已更新则跳过）……
where python >nul 2>nul && (python scripts\update_trade.py --max-age 7 --soft-fail) || (where py >nul 2>nul && (py scripts\update_trade.py --max-age 7 --soft-fail) || echo 未找到 Python，跳过更新，直接打开图谱。)
echo 正在更新天然气价格（今天已更新则跳过）……
where python >nul 2>nul && (python scripts\update_prices.py --max-age 1 --soft-fail) || (where py >nul 2>nul && (py scripts\update_prices.py --max-age 1 --soft-fail))
start "" "%~dp0index.html"
timeout /t 3 >nul
