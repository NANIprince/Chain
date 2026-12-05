#!/bin/bash
cd "$(dirname "$0")"
echo "正在检查并更新进出口数据（7 天内已更新则跳过）……"
if command -v python3 >/dev/null 2>&1; then
  python3 scripts/update_trade.py --max-age 7 --soft-fail
  echo "正在更新铁矿石价格（今天已更新则跳过）……"
  python3 scripts/update_prices.py --max-age 1 --soft-fail
else
  echo "未找到 python3，跳过更新，直接打开图谱。"
fi
open index.html
