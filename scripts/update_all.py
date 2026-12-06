#!/usr/bin/env python3
"""
一次更新所有品种（或指定品种）的数据：价格、进出口、周度数据、新闻，最后重建首页摘要。

每日自动更新（.github/workflows/update-trade.yml）和分支预览（preview-data.yml）都用这个脚本。
本地也可以在仓库根目录运行：
    python scripts/update_all.py                      # 全部品种
    python scripts/update_all.py --only corn wheat    # 只更新这几个（文件夹名去掉 -map）
    python scripts/update_all.py --skip-news          # 不抓新闻

做法：
  - 每个品种文件夹 xxx-map/scripts/ 里有哪些脚本就跑哪些：update_prices.py → update_trade.py → update_weekly.py → update_news.py
  - 品种之间同时进行（线程），各自的输出攒在一起最后按品种打印，方便看日志
  - 进出口（UN Comtrade）有频率限制：同一时间只跑一个品种；且 7 天内更新过就跳过（年度数据，不必每天下载）
  - 新闻（Google 新闻）同一时间最多 2 个品种；还没有自动新闻的品种先从 2024-12 起按月回补
  - 一个脚本失败不影响其他脚本和其他品种；全部结束后打印汇总
"""
import argparse, glob, os, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITS = {"update_trade.py": threading.Semaphore(1), "update_news.py": threading.Semaphore(2)}
ORDER = ["update_prices.py", "update_trade.py", "update_weekly.py", "update_news.py"]


def steps_for(folder, a):
    sd = os.path.join(ROOT, folder, "scripts")
    out = []
    for name in ORDER:
        if not os.path.exists(os.path.join(sd, name)):
            continue
        args = []
        if name == "update_prices.py" and a.skip_prices:
            continue
        if name == "update_trade.py":
            if a.skip_trade:
                continue
            args = ["--max-age", str(a.trade_max_age)]
        if name == "update_news.py":
            if a.skip_news:
                continue
            try:
                has = re.search(r"^  \[", open(os.path.join(ROOT, folder, "data", "news_auto.js"), encoding="utf-8").read(), re.M)
            except OSError:
                has = None
            if not has:
                args = ["--backfill", "2024-12"]
        out.append((name, args))
    return out


def run_folder(folder, a):
    log, results = [], []
    for name, args in steps_for(folder, a):
        lock = LIMITS.get(name)
        t0 = time.time()
        if lock:
            lock.acquire()
        try:
            p = subprocess.run([sys.executable, os.path.join(folder, "scripts", name)] + args, cwd=ROOT,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        finally:
            if lock:
                lock.release()
        ok = p.returncode == 0
        results.append((name, ok, time.time() - t0))
        log.append(f"--- {folder}/scripts/{name} {' '.join(args)}（{time.time() - t0:.0f} 秒，{'成功' if ok else '失败'}）")
        log.append((p.stdout + p.stderr).rstrip())
    return folder, log, results


def main():
    ap = argparse.ArgumentParser(description="更新所有品种的数据")
    ap.add_argument("--only", nargs="*", help="只更新这些品种（文件夹名去掉 -map，如 corn wheat）")
    ap.add_argument("--skip-news", action="store_true")
    ap.add_argument("--skip-trade", action="store_true")
    ap.add_argument("--skip-prices", action="store_true")
    ap.add_argument("--trade-max-age", type=int, default=7, help="进出口数据几天内更新过就跳过（0 = 总是下载）")
    ap.add_argument("--workers", type=int, default=6, help="同时更新几个品种")
    a = ap.parse_args()
    folders = sorted(os.path.basename(os.path.dirname(d)) for d in glob.glob(os.path.join(ROOT, "*-map", "scripts")))
    if a.only:
        folders = [f for f in folders if f.replace("-map", "") in a.only or f in a.only]
    if not folders:
        print("没有找到要更新的品种（--only 里的品种文件夹还不存在？）。")
        return
    print(f"更新 {len(folders)} 个品种：{'、'.join(folders)}", flush=True)
    t0 = time.time()
    summary = []
    with ThreadPoolExecutor(a.workers) as ex:
        for folder, log, results in ex.map(lambda f: run_folder(f, a), folders):
            print(f"\n========== {folder} ==========")
            print("\n".join(log), flush=True)
            summary += [(folder, *r) for r in results]
    # 首页摘要（各品种主线周均价、最新新闻），首页只需加载这一个小文件
    p = subprocess.run([sys.executable, os.path.join("scripts", "build_home.py")], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("\n" + (p.stdout + p.stderr).rstrip())
    print(f"\n========== 汇总（共 {time.time() - t0:.0f} 秒）==========")
    for folder, name, ok, sec in summary:
        print(f"  {'✓' if ok else '✗'} {folder:<14} {name:<18} {sec:5.0f} 秒")
    bad = [s for s in summary if not s[2]]
    print(f"  {len(summary) - len(bad)} 个成功，{len(bad)} 个失败（失败的保留旧数据）。")


if __name__ == "__main__":
    main()
