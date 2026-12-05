"""引擎共用的小工具：读取品种设置、路径、HTTP 下载重试。"""
import datetime, os, re, time, urllib.error, urllib.request


class Cfg(dict):
    """品种设置：脚本里大写的变量（NAME、NS、SERIES……）加上路径。用 cfg.X 读取。"""
    __getattr__ = dict.get


def load_cfg(g, defaults):
    """g 是品种脚本的 globals()。返回 Cfg，含 ROOT（品种文件夹）、KEY（如 copper）。"""
    cfg = Cfg(defaults)
    cfg.update({k: v for k, v in g.items() if k.isupper()})
    here = os.path.dirname(os.path.abspath(g["__file__"]))
    cfg["ROOT"] = os.path.dirname(here)
    cfg["FOLDER"] = os.path.basename(cfg["ROOT"])           # 如 copper-map
    cfg.setdefault("KEY", cfg["FOLDER"].replace("-map", ""))
    if not cfg.get("UA"):
        cfg["UA"] = f"Mozilla/5.0 (compatible; {cfg['FOLDER']}/1.0)"
    return cfg


def get(url, headers=None, tries=4, timeout=60, raw=False, fail=SystemExit):
    """下载 url，网络错误时等 2、4、6… 秒重试。raw=True 返回 bytes。失败时抛出 fail。"""
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=timeout) as r:
                body = r.read()
                return body if raw else body.decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            if i + 1 < tries:
                time.sleep(2 * (i + 1))
    raise fail(f"下载失败：{url}\n  原因：{last}")


def file_age_days(path, pattern):
    """文件里按 pattern（含一个日期分组）找生成日期，返回距今天数；没有文件或找不到返回 None。"""
    try:
        with open(path, encoding="utf-8") as f:
            m = re.search(pattern, f.read())
        return (datetime.date.today() - datetime.date.fromisoformat(m.group(1))).days if m else None
    except OSError:
        return None


def soft_run(fn, what):
    """--soft-fail：失败时保留旧数据，只打印原因，不报错退出。"""
    try:
        fn()
    except SystemExit as e:
        if e.code not in (None, 0):
            print(f"⚠ {what}没有成功，继续使用旧数据。原因：{e}")
    except Exception as e:
        print(f"⚠ {what}没有成功，继续使用旧数据。原因：{e!r}")


def rebuild_home():
    """价格或新闻更新后顺便重建首页摘要 home-data.js（失败不影响本品种）。"""
    try:
        from . import home
        home.build(quiet=True)
    except Exception as e:
        print(f"  （首页摘要没有重建：{e!r}）")
