// 周度面板：先定义指标，再每周加一行数字。
// 指标列：id, 名称, 类型(流量/存量), 单位, 关联节点id, 说明
// 每周一行：["2026-W49", 指标1, 指标2, ..., "来源"]
// 由 scripts/update_weekly.py 从 EIA 周报自动生成（GitHub Actions 每天运行）；第一次运行前为空。
OIL.weeklySeries = [
];
OIL.weekly = [
];
