#!/bin/bash
cd "$(dirname "$0")"
echo "正在下载天然气期货价格和汇率，约需半分钟……"
python3 scripts/update_prices.py "$@"
read -p "按回车键关闭"
