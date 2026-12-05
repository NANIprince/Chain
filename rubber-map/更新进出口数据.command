#!/bin/bash
cd "$(dirname "$0")"
echo "正在从 UN Comtrade 下载天然橡胶进出口数据，约需 1-3 分钟……"
python3 scripts/update_trade.py "$@"
read -p "按回车键关闭"
