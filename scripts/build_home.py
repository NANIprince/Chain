#!/usr/bin/env python3
"""重建首页摘要 home-data.js（各品种主线周均价、涨跌、最新新闻）。逻辑在 shared/py/chainkit/home.py。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared", "py"))
from chainkit import home

if __name__ == "__main__":
    home.build()
