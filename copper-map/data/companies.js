// 主要企业：一行 = 某节点的一家企业
// 列：节点id, 企业名, 角色, 2024 占比%, 2025 占比%, 2026F 占比%, 来源/备注
// ⚠ 第一版：占比按公司年报产量 ÷ 该国矿产量粗估【估】，使用前请核实。节点详情只显示占比 ≥ meta.js 里 companyMinShare 的企业。
CU.companies = [
  ["CL", "BHP（Escondida 等）",     "矿山", 25, 24, null, "【估】Escondida 年产 100 万吨以上；2026-09 致命事故后一度停产"],
  ["CL", "Codelco 智利国家铜业",    "矿山", 24, 25, null, "【估】El Teniente 2025-07、2026-10 两次事故"],
  ["CL", "Antofagasta",              "矿山", 12, 12, null, "【估】Los Pelambres、Centinela 等"],
  ["PE", "Southern Copper",          "矿山", 15, 15, null, "【估】"],
  ["PE", "Antamina（BHP/嘉能可等合资）", "矿山", 15, 16, null, "【估】"],
  ["PE", "Freeport（Cerro Verde）",  "矿山", 15, 15, null, "【估】"],
  ["PE", "MMG 五矿资源（Las Bambas）", "矿山", 11, 13, null, "【估】"],
  ["CD", "洛阳钼业（TFM、KFM）",     "矿山", 22, 20, null, "【估】2024 年产铜约 65 万吨"],
  ["CD", "Ivanhoe / 紫金（卡莫阿-卡库拉）", "矿山", 15, 12, null, "【估】2025-05 地震诱发矿井进水后减产，尚未完全恢复"],
  ["IDP", "Freeport Indonesia（格拉斯伯格）", "矿山", 75, 70, null, "【估】2025-09 泥石流后分阶段复产"],
  ["CN", "江西铜业",                 "冶炼", 12, 11, null, "【估】国内精炼铜产量占比"],
  ["CN", "铜陵有色",                 "冶炼", 10, 10, null, "【估】"],
];
