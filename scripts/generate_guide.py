"""生成 HTML 版《私人观赛指南》v2: 官方动感风 + 4 大互动。

互动:
  1. 点队伍 -> Modal 详情卡
  2. 对阵模拟器 (前端 1000 次 Poisson 实时算)
  3. 32 强 Bracket 可视化
  4. 时区切换 (北京/美东/美中/美西)
"""
import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DESKTOP = Path.home() / "Desktop"

teams = json.loads((DATA_DIR / "teams.json").read_text())
groups = json.loads((DATA_DIR / "groups.json").read_text())
preds = json.loads((DATA_DIR / "predictions.json").read_text())


def _load(name, default):
    """赛果接入相关文件: 缺失/损坏都退化为默认值, 保证赛前也能正常出图。"""
    p = DATA_DIR / name
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text())
    except (ValueError, OSError):
        return default


standings = _load("standings.json", {"groups": {}, "tournament_started": False, "updated_at": None})
fixtures = _load("fixtures.json", {})
results = _load("results.json", {"meta": {}, "results": {}})

# 国旗 emoji
FLAGS = {
    "Mexico": "🇲🇽", "South Africa": "🇿🇦", "South Korea": "🇰🇷", "Czech Republic": "🇨🇿",
    "Canada": "🇨🇦", "Bosnia and Herzegovina": "🇧🇦", "Qatar": "🇶🇦", "Switzerland": "🇨🇭",
    "Brazil": "🇧🇷", "Morocco": "🇲🇦", "Haiti": "🇭🇹", "Scotland": "🏴󠁧󠁢󠁳󠁣󠁴󠁿",
    "United States": "🇺🇸", "Paraguay": "🇵🇾", "Australia": "🇦🇺", "Turkey": "🇹🇷",
    "Germany": "🇩🇪", "Curacao": "🇨🇼", "Ivory Coast": "🇨🇮", "Ecuador": "🇪🇨",
    "Netherlands": "🇳🇱", "Japan": "🇯🇵", "Sweden": "🇸🇪", "Tunisia": "🇹🇳",
    "Belgium": "🇧🇪", "Egypt": "🇪🇬", "Iran": "🇮🇷", "New Zealand": "🇳🇿",
    "Spain": "🇪🇸", "Cape Verde": "🇨🇻", "Saudi Arabia": "🇸🇦", "Uruguay": "🇺🇾",
    "France": "🇫🇷", "Senegal": "🇸🇳", "Iraq": "🇮🇶", "Norway": "🇳🇴",
    "Argentina": "🇦🇷", "Algeria": "🇩🇿", "Austria": "🇦🇹", "Jordan": "🇯🇴",
    "Portugal": "🇵🇹", "DR Congo": "🇨🇩", "Uzbekistan": "🇺🇿", "Colombia": "🇨🇴",
    "England": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "Croatia": "🇭🇷", "Ghana": "🇬🇭", "Panama": "🇵🇦",
}

# 把 flag 注入 teams (前端用)
for name in teams:
    teams[name]["flag"] = FLAGS.get(name, "🏳️")
    teams[name]["p_champion"] = preds[name]["p_champion"]
    teams[name]["p_sf"] = preds[name]["p_sf"]
    teams[name]["p_qf"] = preds[name]["p_qf"]
    teams[name]["p_r16"] = preds[name]["p_r16"]
    teams[name]["p_advance_r32"] = preds[name]["p_advance_r32"]

# 给 bracket 用: 32 强按 Elo 排序的种子, 第 i 号 vs 第 (32-i+1) 号
# (简化版 bracket, 真正 FIFA bracket 见 wiki, 但需 8 个 best-3rd 名单才能完整确定)
all_predicted_r32 = sorted(
    teams.values(), key=lambda t: -t["p_advance_r32"]
)[:32]
r32_pairs = []
for i in range(16):
    r32_pairs.append((all_predicted_r32[i]["name"], all_predicted_r32[31 - i]["name"]))

# 关键比赛 (datetime ISO 用 UTC, 前端按时区显示)
KEY_MATCHES = [
    {
        "utc": "2026-06-11T20:00:00Z",  # 墨城 14:00 CDT = 20:00 UTC
        "match": f"墨西哥 {FLAGS['Mexico']} vs 南非 {FLAGS['South Africa']}",
        "group": "A",
        "venue": "Estadio Azteca · 墨西哥城",
        "tag": "🎉 开幕战",
    },
    {
        "utc": "2026-06-12T22:00:00Z",  # 多伦多 18:00 ET = 22:00 UTC
        "match": f"加拿大 {FLAGS['Canada']} vs 波黑 {FLAGS['Bosnia and Herzegovina']}",
        "group": "B",
        "venue": "BMO Field · 多伦多",
        "tag": "🏠 东道主",
    },
    {
        "utc": "2026-06-13T01:00:00Z",  # LA 18:00 PT = 次日 01:00 UTC
        "match": f"美国 {FLAGS['United States']} vs 巴拉圭 {FLAGS['Paraguay']}",
        "group": "D",
        "venue": "SoFi Stadium · 洛杉矶",
        "tag": "🏠 东道主",
    },
    {
        "utc": "2026-06-15T19:00:00Z",  # 估测: 西班牙 vs 沙特
        "match": f"西班牙 {FLAGS['Spain']} vs 沙特 {FLAGS['Saudi Arabia']}",
        "group": "H",
        "venue": "TBD · 美国",
        "tag": "⭐ 夺冠热门",
    },
    {
        "utc": "2026-06-16T22:00:00Z",
        "match": f"阿根廷 {FLAGS['Argentina']} vs 阿尔及利亚 {FLAGS['Algeria']}",
        "group": "J",
        "venue": "TBD · 美国",
        "tag": "⭐ 夺冠热门",
    },
    {
        "utc": "2026-07-19T19:00:00Z",  # 决赛 15:00 ET
        "match": "🏆 总决赛 🏆",
        "group": "—",
        "venue": "MetLife Stadium · 新泽西",
        "tag": "🏆 决赛",
    },
]


# ============ HTML ============
ranked = sorted(preds.values(), key=lambda x: -x["p_champion"])

# 数据 JSON 注入前端
teams_json = json.dumps(teams, ensure_ascii=False)
groups_json = json.dumps(groups, ensure_ascii=False)
matches_json = json.dumps(KEY_MATCHES, ensure_ascii=False)
r32_pairs_json = json.dumps(r32_pairs, ensure_ascii=False)
standings_json = json.dumps(standings.get("groups", {}), ensure_ascii=False)
fixtures_json = json.dumps(fixtures, ensure_ascii=False)
results_json = json.dumps(results.get("results", {}), ensure_ascii=False)

# 赛前/赛后状态 + 最后更新时间(供 hero / footer 显示)
phase_label = "赛事进行中" if standings.get("tournament_started") else "赛前预测"
updated_at = standings.get("updated_at") or datetime.now().strftime("%Y-%m-%d %H:%M")
if "T" in str(updated_at):  # ISO 时间戳 → 可读 "YYYY-MM-DD HH:MM"
    updated_at = str(updated_at).split("+")[0].replace("T", " ")[:16]


html = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WC 2026 · 私人观赛指南</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;600;800;900&display=swap" rel="stylesheet">
<style>
:root {
  --us-blue: #002F87;
  --mx-red: #E10600;
  --ca-red: #D52B1E;
  --mx-green: #00853E;
  --gold: #FFC72C;
  --bg: #0a0a0f;
  --bg-card: #14141f;
  --bg-card-2: #1a1a2a;
  --text: #f5f5f7;
  --text-dim: #8b8b9e;
  --border: rgba(255,255,255,0.08);
}

* { margin:0; padding:0; box-sizing:border-box; }

body {
  font-family: 'Inter', -apple-system, "PingFang SC", sans-serif;
  background: var(--bg);
  color: var(--text);
  overflow-x: hidden;
  line-height: 1.6;
}

body::before {
  content: '';
  position: fixed;
  inset: 0;
  background:
    radial-gradient(ellipse 80% 50% at 20% 0%, rgba(225,6,0,0.15), transparent),
    radial-gradient(ellipse 60% 50% at 80% 0%, rgba(0,47,135,0.15), transparent),
    radial-gradient(ellipse 50% 30% at 50% 100%, rgba(0,133,62,0.12), transparent);
  pointer-events: none;
  z-index: 0;
}

.container { max-width: 1280px; margin: 0 auto; padding: 0 24px; position: relative; z-index: 1; }

/* ===== HERO ===== */
.hero {
  padding: 80px 0 60px;
  position: relative;
  overflow: hidden;
}
.hero-bands {
  position: absolute;
  top: 0; right: -100px;
  display: flex;
  gap: 16px;
  transform: skewX(-20deg);
  opacity: 0.7;
}
.hero-bands span {
  display: block;
  width: 60px;
  height: 400px;
}
.hero-bands span:nth-child(1) { background: var(--mx-red); }
.hero-bands span:nth-child(2) { background: var(--us-blue); }
.hero-bands span:nth-child(3) { background: var(--mx-green); }
.hero-bands span:nth-child(4) { background: var(--gold); width: 20px; }

.hero h1 {
  font-family: 'Bebas Neue', 'Inter', sans-serif;
  font-size: clamp(80px, 14vw, 200px);
  line-height: 0.85;
  letter-spacing: -2px;
  font-weight: 400;
  background: linear-gradient(180deg, #fff 0%, #999 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 8px;
}
.hero h1 .accent {
  background: linear-gradient(135deg, var(--mx-red), var(--gold), var(--us-blue));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.hero .tagline {
  font-size: 18px;
  color: var(--text-dim);
  max-width: 600px;
  margin-bottom: 32px;
}
.hero .stats {
  display: flex;
  gap: 32px;
  flex-wrap: wrap;
}
.hero .stat {
  border-left: 3px solid var(--gold);
  padding-left: 16px;
}
.hero .stat .v {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 48px;
  line-height: 1;
  color: var(--gold);
  letter-spacing: 1px;
}
.hero .stat .l {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 2px;
  color: var(--text-dim);
  margin-top: 4px;
}

/* ===== TOOLBAR ===== */
.toolbar {
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(10,10,15,0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border);
  padding: 12px 0;
  margin: 40px 0;
}
.toolbar-inner {
  display: flex;
  gap: 24px;
  align-items: center;
  flex-wrap: wrap;
}
.tz-switcher {
  display: flex;
  gap: 4px;
  background: var(--bg-card);
  padding: 4px;
  border-radius: 999px;
}
.tz-btn {
  padding: 6px 14px;
  font-size: 13px;
  background: transparent;
  border: none;
  color: var(--text-dim);
  cursor: pointer;
  border-radius: 999px;
  font-weight: 600;
  transition: all 0.2s;
}
.tz-btn.active {
  background: var(--gold);
  color: var(--bg);
}
.tz-label { font-size: 12px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; }

/* ===== SECTION HEADER ===== */
.sec {
  margin: 80px 0;
}
.sec-h {
  display: flex;
  align-items: baseline;
  gap: 16px;
  margin-bottom: 32px;
  border-bottom: 1px solid var(--border);
  padding-bottom: 16px;
}
.sec-num {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 60px;
  color: var(--gold);
  line-height: 1;
}
.sec-h h2 {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 48px;
  letter-spacing: 1px;
  line-height: 1;
}
.sec-h .sub {
  color: var(--text-dim);
  font-size: 14px;
  margin-left: auto;
}

/* ===== TOP TEAM CARDS ===== */
.top-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}
.team-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.25s;
  position: relative;
  overflow: hidden;
}
.team-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0;
  width: 4px;
  height: 100%;
  background: var(--rank-color, var(--text-dim));
}
.team-card[data-rank="1"] { --rank-color: var(--gold); }
.team-card[data-rank="2"] { --rank-color: #c0c0c0; }
.team-card[data-rank="3"] { --rank-color: #cd7f32; }

.team-card:hover {
  transform: translateY(-4px);
  background: var(--bg-card-2);
  border-color: var(--gold);
  box-shadow: 0 12px 40px rgba(255,199,44,0.15);
}
.tc-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}
.tc-rank {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 36px;
  color: var(--rank-color, var(--text-dim));
  line-height: 1;
}
.tc-group {
  background: rgba(255,255,255,0.06);
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1px;
}
.tc-name {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 22px;
  font-weight: 800;
  margin-bottom: 4px;
}
.tc-name .flag { font-size: 32px; }
.tc-elo { color: var(--text-dim); font-size: 12px; margin-bottom: 16px; }
.tc-prob {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 8px;
}
.tc-prob-label { font-size: 11px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; }
.tc-prob-val {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 32px;
  color: var(--gold);
  line-height: 1;
}
.tc-bar {
  height: 4px;
  background: rgba(255,255,255,0.05);
  border-radius: 2px;
  overflow: hidden;
}
.tc-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--mx-red), var(--gold));
  box-shadow: 0 0 12px rgba(255,199,44,0.6);
  transition: width 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* ===== SIMULATOR ===== */
.sim {
  background: linear-gradient(135deg, var(--bg-card) 0%, var(--bg-card-2) 100%);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 40px;
  position: relative;
  overflow: hidden;
}
.sim::before {
  content: '';
  position: absolute;
  top: -50%; right: -10%;
  width: 60%;
  height: 200%;
  background: linear-gradient(135deg, transparent, rgba(0,47,135,0.1), transparent);
  transform: skewX(-20deg);
  pointer-events: none;
}
.sim-pickers {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 24px;
  align-items: end;
  margin-bottom: 32px;
  position: relative;
}
.sim-picker label {
  display: block;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 2px;
  color: var(--text-dim);
  margin-bottom: 8px;
}
.sim-picker select {
  width: 100%;
  padding: 14px 18px;
  background: var(--bg);
  border: 1px solid var(--border);
  color: var(--text);
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
  cursor: pointer;
  font-family: inherit;
}
.sim-vs {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 48px;
  color: var(--gold);
  padding-bottom: 8px;
}
.sim-btn {
  display: block;
  width: 100%;
  padding: 16px;
  background: linear-gradient(135deg, var(--mx-red), var(--gold));
  border: none;
  color: #fff;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: 1px;
  text-transform: uppercase;
  border-radius: 12px;
  cursor: pointer;
  transition: transform 0.15s;
}
.sim-btn:hover { transform: scale(1.02); }
.sim-btn:active { transform: scale(0.98); }
.sim-result {
  margin-top: 32px;
  opacity: 0;
  transition: opacity 0.3s;
}
.sim-result.show { opacity: 1; }
.sim-score {
  text-align: center;
  font-family: 'Bebas Neue', sans-serif;
  font-size: 96px;
  letter-spacing: 4px;
  line-height: 1;
  margin: 20px 0;
}
.sim-score .a { color: var(--mx-red); }
.sim-score .b { color: var(--us-blue); }
.sim-score .sep { color: var(--text-dim); margin: 0 16px; }
.sim-bars {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 12px;
  margin-top: 24px;
}
.sim-bar {
  background: var(--bg);
  padding: 16px;
  border-radius: 12px;
  text-align: center;
  border-top: 3px solid var(--c);
}
.sim-bar.win { --c: var(--mx-red); }
.sim-bar.draw { --c: var(--text-dim); }
.sim-bar.loss { --c: var(--us-blue); }
.sim-bar-label { font-size: 11px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; }
.sim-bar-val {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 36px;
  color: var(--c);
  line-height: 1;
  margin-top: 6px;
}

/* ===== GROUPS ===== */
.groups-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}
.group-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 20px;
  position: relative;
  overflow: hidden;
}
.group-card::before {
  content: '';
  position: absolute;
  top: 0; right: 0;
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, transparent 50%, rgba(255,199,44,0.1) 50%);
}
.group-card h3 {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 36px;
  color: var(--gold);
  margin-bottom: 16px;
  letter-spacing: 2px;
}
.group-team {
  display: grid;
  grid-template-columns: 32px 1fr auto auto;
  gap: 8px;
  align-items: center;
  padding: 10px 0;
  border-top: 1px solid var(--border);
  cursor: pointer;
  transition: background 0.15s;
  padding-left: 8px;
  margin: 0 -8px;
  border-radius: 6px;
}
.group-team:hover { background: rgba(255,199,44,0.06); }
.group-team .gflag { font-size: 22px; }
.group-team .gname { font-weight: 600; font-size: 14px; }
.group-team .gelo { font-size: 12px; color: var(--text-dim); font-variant-numeric: tabular-nums; }
.group-team .gprob {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 18px;
  color: var(--gold);
}

/* ===== BRACKET (双向对称 · 决赛居中, 整屏可见) ===== */
.bracket-wrap {
  overflow-x: auto;
  padding: 8px 0 28px;
  /* 拉通到整屏宽度, 不被 1280 容器夹住; 两侧留白与正文对齐 */
  position: relative;
  left: 50%;
  width: 100vw;
  transform: translateX(-50%);
  padding-left: max(24px, calc((100vw - 1232px) / 2));
  padding-right: max(24px, calc((100vw - 1232px) / 2));
}
.bracket {
  display: flex;
  align-items: stretch;     /* 各列等高 → space-around 中心点对齐 */
  gap: 10px;
  min-width: 980px;
  margin: 0 auto;
}
.br-col {
  display: flex;
  flex-direction: column;
  flex: 1 1 0;
  min-width: 112px;
}
.br-col.center { flex: 0 0 176px; }
.br-col-h {
  flex: 0 0 auto;           /* 表头脱离 space-around 流, 不再挤偏各轮 */
  font-family: 'Bebas Neue', sans-serif;
  font-size: 15px;
  color: var(--gold);
  text-align: center;
  letter-spacing: 1.5px;
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid var(--border);
}
.br-col-body {
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
  justify-content: space-around;
}
.br-col.center .br-col-body { justify-content: center; gap: 12px; }
.br-match {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 5px 8px;
  margin: 3px 0;
  cursor: pointer;
  transition: border-color 0.2s, transform 0.2s;
}
.br-col.left  .br-match:hover { border-color: var(--gold); transform: translateX(3px); }
.br-col.right .br-match:hover { border-color: var(--gold); transform: translateX(-3px); }
.br-col.center .br-match:hover { border-color: var(--gold); }
.br-team {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 2px 0;
  font-size: 12px;
  color: var(--text-dim);
}
.br-col.right .br-team { flex-direction: row-reverse; }   /* 右半镜像 */
.br-team .bname { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.br-team .bflag { margin-right: 5px; }
.br-team .bprob { flex: 0 0 auto; font-variant-numeric: tabular-nums; }
.br-team.winner { color: var(--text); font-weight: 700; }
.br-team.winner .bprob { color: var(--gold); }
.br-match.final { border-color: rgba(255,199,44,0.5); }
/* 冠军牌 */
.br-champ {
  text-align: center;
  padding: 14px 10px;
  border-radius: 12px;
  border: 1px solid var(--gold);
  background: linear-gradient(135deg, var(--bg-card), rgba(255,199,44,0.18));
  box-shadow: 0 8px 30px rgba(255,199,44,0.12);
}
.br-champ .bc-trophy { font-size: 26px; line-height: 1; }
.br-champ .bc-flag { font-size: 34px; line-height: 1.15; }
.br-champ .bc-name { font-family: 'Bebas Neue', sans-serif; font-size: 24px; color: var(--gold); letter-spacing: 1px; }
.br-champ .bc-tag { font-size: 9px; color: var(--text-dim); letter-spacing: 1.5px; margin-top: 2px; }

/* ===== KEY MATCHES ===== */
.km-table {
  background: var(--bg-card);
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid var(--border);
}
.km-row {
  display: grid;
  grid-template-columns: 110px 1fr 140px 140px 1fr;
  gap: 16px;
  padding: 18px 20px;
  align-items: center;
  border-bottom: 1px solid var(--border);
}
.km-row:last-child { border-bottom: none; }
.km-row.head {
  background: rgba(255,255,255,0.04);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: var(--text-dim);
}
.km-tag {
  display: inline-block;
  padding: 4px 10px;
  background: rgba(255,199,44,0.15);
  color: var(--gold);
  border-radius: 4px;
  font-size: 12px;
  font-weight: 700;
}
.km-match { font-weight: 600; }
.km-time {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 22px;
  color: var(--gold);
  letter-spacing: 1px;
}
.km-date { font-size: 13px; color: var(--text-dim); }
.km-venue { font-size: 13px; color: var(--text-dim); }

/* ===== 状态徽标 ===== */
.phase-badge {
  display: inline-flex; align-items: center; gap: 8px; margin-top: 14px;
  background: var(--bg-card); border: 1px solid var(--border); border-radius: 999px;
  padding: 7px 16px; font-size: 13px; color: var(--text-dim);
}
.phase-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--mx-green); box-shadow: 0 0 8px var(--mx-green); }

/* ===== 小组赛实况 + 实时积分榜 ===== */
.live-scores { margin-bottom: 36px; }
.ls-note, .ls-empty {
  background: rgba(255,199,44,0.08); border: 1px solid rgba(255,199,44,0.25);
  color: var(--gold); border-radius: 12px; padding: 14px 18px; font-size: 14px; margin-bottom: 20px;
}
.ls-md { font-family: 'Bebas Neue', sans-serif; font-size: 20px; letter-spacing: 1px; color: var(--text-dim); margin: 20px 0 10px; }
.ls-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px,1fr)); gap: 12px; }
.ls-match {
  display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 8px;
  background: var(--bg-card); border: 1px solid var(--border); border-radius: 10px; padding: 13px 14px; position: relative;
}
.ls-match.done { border-color: rgba(0,133,62,0.4); }
.ls-team { font-size: 13px; font-weight: 600; }
.ls-team.r { text-align: right; }
.ls-team.w { color: var(--gold); }
.ls-score { font-family: 'Bebas Neue', sans-serif; font-size: 22px; color: var(--text); min-width: 58px; text-align: center; letter-spacing: 1px; }
.ls-score.vs { font-size: 13px; color: var(--text-dim); font-family: 'Inter', sans-serif; letter-spacing: 0; }
.ls-grp { position: absolute; top: -8px; left: 12px; font-size: 10px; color: var(--text-dim); background: var(--bg); padding: 0 6px; }
.standings-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px,1fr)); gap: 16px; }
.st-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: 16px; padding: 18px; }
.st-card h3 { font-family: 'Bebas Neue', sans-serif; font-size: 22px; letter-spacing: 1px; margin-bottom: 10px; color: var(--gold); }
.st-row {
  display: grid; grid-template-columns: 24px 1fr 26px 26px 26px 26px 38px 34px;
  align-items: center; gap: 4px; padding: 7px 6px; font-size: 13px; border-bottom: 1px solid var(--border); cursor: pointer;
}
.st-row:last-child { border-bottom: none; }
.st-head { font-size: 10px; text-transform: uppercase; color: var(--text-dim); cursor: default; letter-spacing: .5px; }
.st-row.adv { background: rgba(0,133,62,0.10); }
.st-row.adv .st-pos { color: var(--mx-green); font-weight: 800; }
.st-name { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.st-name .flag { margin-right: 5px; }
.st-pts { font-weight: 800; color: var(--gold); text-align: center; }
.st-pos { text-align: center; color: var(--text-dim); }

/* ===== MODAL ===== */
.modal {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.8);
  backdrop-filter: blur(8px);
  display: none;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 20px;
}
.modal.show { display: flex; }
.modal-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 40px;
  max-width: 500px;
  width: 100%;
  position: relative;
  animation: pop 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes pop {
  from { transform: scale(0.9); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}
.modal-close {
  position: absolute;
  top: 16px; right: 16px;
  background: none;
  border: none;
  color: var(--text-dim);
  font-size: 28px;
  cursor: pointer;
  line-height: 1;
}
.modal-flag { font-size: 80px; text-align: center; margin-bottom: 12px; }
.modal-name {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 56px;
  text-align: center;
  letter-spacing: 2px;
  line-height: 1;
  background: linear-gradient(135deg, var(--mx-red), var(--gold), var(--us-blue));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.modal-group-info {
  text-align: center;
  color: var(--text-dim);
  margin: 8px 0 24px;
  font-size: 14px;
}
.modal-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.modal-stat {
  background: var(--bg);
  padding: 16px;
  border-radius: 10px;
  text-align: center;
}
.modal-stat-l { font-size: 11px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; }
.modal-stat-v {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 28px;
  color: var(--gold);
  margin-top: 4px;
  line-height: 1;
}
.modal-section-title {
  margin-top: 24px;
  margin-bottom: 12px;
  font-size: 12px;
  letter-spacing: 2px;
  color: var(--text-dim);
  text-transform: uppercase;
}
.modal-progress {
  display: grid;
  gap: 8px;
}
.mp-row {
  display: grid;
  grid-template-columns: 60px 1fr 50px;
  align-items: center;
  gap: 12px;
  font-size: 13px;
}
.mp-row .mp-bar {
  height: 8px;
  background: rgba(255,255,255,0.06);
  border-radius: 4px;
  overflow: hidden;
}
.mp-row .mp-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--us-blue), var(--gold));
  border-radius: 4px;
}
.mp-row .mp-val {
  font-family: 'Bebas Neue', sans-serif;
  color: var(--gold);
  font-size: 16px;
}

footer {
  margin-top: 100px;
  padding: 40px 0;
  border-top: 1px solid var(--border);
  text-align: center;
  color: var(--text-dim);
  font-size: 13px;
}

@media (max-width: 720px) {
  .hero-bands { display: none; }
  .sim-pickers { grid-template-columns: 1fr; }
  .sim-vs { text-align: center; }
  .km-row { grid-template-columns: 1fr 1fr; gap: 8px; }
  .km-row .km-venue, .km-row.head { display: none; }
}
</style>
</head>
<body>

<div class="hero container">
  <div class="hero-bands"><span></span><span></span><span></span><span></span></div>
  <h1>WORLD CUP <span class="accent">26</span></h1>
  <p class="tagline">基于 10,000 次蒙特卡洛模拟 · Elo + FIFA 排名 · 实时可交互</p>
  <div class="phase-badge"><span class="phase-dot"></span>__PHASE_LABEL__ · 最后更新 __UPDATED_AT__</div>
  <div class="stats">
    <div class="stat"><div class="v">48</div><div class="l">球队</div></div>
    <div class="stat"><div class="v">12</div><div class="l">小组</div></div>
    <div class="stat"><div class="v">104</div><div class="l">场次</div></div>
    <div class="stat"><div class="v">39</div><div class="l">天</div></div>
    <div class="stat"><div class="v">16</div><div class="l">主办城市</div></div>
  </div>
</div>

<div class="toolbar">
  <div class="container toolbar-inner">
    <span class="tz-label">时区</span>
    <div class="tz-switcher" id="tzSwitcher">
      <button class="tz-btn active" data-tz="BJ">北京</button>
      <button class="tz-btn" data-tz="ET">美东</button>
      <button class="tz-btn" data-tz="CT">美中</button>
      <button class="tz-btn" data-tz="PT">美西</button>
    </div>
  </div>
</div>

<div class="container">

<section class="sec">
  <div class="sec-h">
    <div class="sec-num">01</div>
    <h2>夺冠概率 TOP 16</h2>
    <div class="sub">点任意球队查看完整数据 →</div>
  </div>
  <div class="top-grid" id="topGrid"></div>
</section>

<section class="sec">
  <div class="sec-h">
    <div class="sec-num">02</div>
    <h2>对阵模拟器</h2>
    <div class="sub">前端实时跑 1000 次模拟</div>
  </div>
  <div class="sim">
    <div class="sim-pickers">
      <div class="sim-picker">
        <label>主队</label>
        <select id="simA"></select>
      </div>
      <div class="sim-vs">VS</div>
      <div class="sim-picker">
        <label>客队</label>
        <select id="simB"></select>
      </div>
    </div>
    <button class="sim-btn" id="simBtn">开始模拟 1000 场</button>
    <div class="sim-result" id="simResult"></div>
  </div>
</section>

<section class="sec">
  <div class="sec-h">
    <div class="sec-num">03</div>
    <h2>12 个小组形势</h2>
    <div class="sub">出线概率 · 夺冠概率</div>
  </div>
  <div class="groups-grid" id="groupsGrid"></div>
</section>

<section class="sec">
  <div class="sec-h">
    <div class="sec-num">04</div>
    <h2>32 强 BRACKET</h2>
    <div class="sub">左右半区 → 决赛居中 · 点队伍看详情</div>
  </div>
  <div class="bracket-wrap">
    <div class="bracket" id="bracket"></div>
  </div>
</section>

<section class="sec">
  <div class="sec-h">
    <div class="sec-num">05</div>
    <h2>关键场次</h2>
    <div class="sub">时区跟随顶部切换</div>
  </div>
  <div class="km-table">
    <div class="km-row head">
      <div>标签</div>
      <div>对阵</div>
      <div>开赛时间</div>
      <div>日期</div>
      <div>场馆</div>
    </div>
    <div id="kmRows"></div>
  </div>
</section>

<section class="sec">
  <div class="sec-h">
    <div class="sec-num">06</div>
    <h2>小组赛实况 · 实时积分榜</h2>
    <div class="sub">开赛后按真实比分自动刷新 · 赛前显示完整赛程</div>
  </div>
  <div id="liveScores" class="live-scores"></div>
  <div id="standingsGrid" class="standings-grid"></div>
</section>

</div>

<div class="modal" id="modal">
  <div class="modal-card">
    <button class="modal-close" id="modalClose">×</button>
    <div class="modal-flag" id="modalFlag"></div>
    <div class="modal-name" id="modalName"></div>
    <div class="modal-group-info" id="modalGroupInfo"></div>
    <div class="modal-stats" id="modalStats"></div>
    <div class="modal-section-title">晋级各轮概率</div>
    <div class="modal-progress" id="modalProgress"></div>
  </div>
</div>

<footer>
  <div class="container">
    数据最后更新 __UPDATED_AT__ · __PHASE_LABEL__<br>
    小组赛比分抓取自 Wikipedia,已结束比赛固定为真实结果,未踢场次由模型预测<br>
    Sources: FIFA · eloratings.net · Wikipedia
  </div>
</footer>

<script>
const TEAMS = __TEAMS_JSON__;
const GROUPS = __GROUPS_JSON__;
const MATCHES = __MATCHES_JSON__;
const R32_PAIRS = __R32_PAIRS_JSON__;
const STANDINGS = __STANDINGS_JSON__;   // {group: [{team,zh,played,win,draw,loss,gf,ga,gd,pts}]}
const FIXTURES = __FIXTURES_JSON__;     // {match_id: {group,matchday,home,away,date}}
const RESULTS = __RESULTS_JSON__;       // {match_id: {home_goals,away_goals,status}}

// 时区: 默认北京, 用户切换
let CURRENT_TZ = 'BJ';
const TZ_OFFSET = { BJ: 8, ET: -4, CT: -5, PT: -7 };  // UTC offset (假设夏令时)
const TZ_LABEL = { BJ: '北京', ET: '美东', CT: '美中', PT: '美西' };

// ============= 渲染 TOP 16 卡片 =============
function renderTopGrid() {
  const sorted = Object.values(TEAMS).sort((a,b) => b.p_champion - a.p_champion);
  const maxP = sorted[0].p_champion;
  const grid = document.getElementById('topGrid');
  grid.innerHTML = sorted.slice(0,16).map((t,i) => `
    <div class="team-card" data-rank="${i+1}" data-team="${t.name}">
      <div class="tc-top">
        <div class="tc-rank">${String(i+1).padStart(2,'0')}</div>
        <div class="tc-group">小组 ${t.group}</div>
      </div>
      <div class="tc-name"><span class="flag">${t.flag}</span> ${t.zh}</div>
      <div class="tc-elo">Elo ${t.elo} · FIFA ${t.fifa_rank || '—'}</div>
      <div class="tc-prob">
        <span class="tc-prob-label">夺冠概率</span>
        <span class="tc-prob-val">${(t.p_champion*100).toFixed(2)}%</span>
      </div>
      <div class="tc-bar"><div class="tc-bar-fill" style="width:${(t.p_champion/maxP*100).toFixed(1)}%"></div></div>
    </div>
  `).join('');
  grid.querySelectorAll('.team-card').forEach(c => {
    c.addEventListener('click', () => openModal(c.dataset.team));
  });
}

// ============= 模态框 =============
function openModal(teamName) {
  const t = TEAMS[teamName];
  document.getElementById('modalFlag').textContent = t.flag;
  document.getElementById('modalName').textContent = t.zh;
  document.getElementById('modalGroupInfo').textContent =
    `${t.name} · 小组 ${t.group} · 历史夺冠 ${t.historical_titles} 次`;
  document.getElementById('modalStats').innerHTML = `
    <div class="modal-stat"><div class="modal-stat-l">Elo 评分</div><div class="modal-stat-v">${t.elo}</div></div>
    <div class="modal-stat"><div class="modal-stat-l">FIFA 排名</div><div class="modal-stat-v">${t.fifa_rank || '—'}</div></div>
    <div class="modal-stat"><div class="modal-stat-l">FIFA 积分</div><div class="modal-stat-v">${t.fifa_points ? Math.round(t.fifa_points) : '—'}</div></div>
    <div class="modal-stat"><div class="modal-stat-l">历史夺冠</div><div class="modal-stat-v">${t.historical_titles}</div></div>
  `;
  const stages = [
    ['出线', t.p_advance_r32],
    ['16强', t.p_r16],
    ['8强', t.p_qf],
    ['4强', t.p_sf],
    ['夺冠', t.p_champion],
  ];
  document.getElementById('modalProgress').innerHTML = stages.map(([k,v]) => `
    <div class="mp-row">
      <div>${k}</div>
      <div class="mp-bar"><div class="mp-fill" style="width:${(v*100).toFixed(1)}%"></div></div>
      <div class="mp-val">${(v*100).toFixed(1)}%</div>
    </div>
  `).join('');
  document.getElementById('modal').classList.add('show');
}
document.getElementById('modalClose').addEventListener('click', () =>
  document.getElementById('modal').classList.remove('show')
);
document.getElementById('modal').addEventListener('click', (e) => {
  if (e.target.id === 'modal') document.getElementById('modal').classList.remove('show');
});

// ============= 对阵模拟器 (前端 Poisson) =============
function poisson(lam) {
  const L = Math.exp(-lam);
  let k = 0, p = 1;
  while (true) {
    k++;
    p *= Math.random();
    if (p <= L) return k - 1;
  }
}
function simulateMatch(aName, bName) {
  const a = TEAMS[aName], b = TEAMS[bName];
  const diff = (a.elo - b.elo) / 200;
  const total = 2.5;
  const muA = Math.max(0.15, (total + diff) / 2);
  const muB = Math.max(0.15, (total - diff) / 2);
  return [poisson(muA), poisson(muB)];
}
function runSim() {
  const a = document.getElementById('simA').value;
  const b = document.getElementById('simB').value;
  if (a === b) { alert('选两支不同的队伍'); return; }
  let win = 0, draw = 0, loss = 0;
  let sumA = 0, sumB = 0;
  for (let i = 0; i < 1000; i++) {
    const [ga, gb] = simulateMatch(a, b);
    sumA += ga; sumB += gb;
    if (ga > gb) win++;
    else if (ga < gb) loss++;
    else draw++;
  }
  const avgA = (sumA / 1000).toFixed(1);
  const avgB = (sumB / 1000).toFixed(1);
  const tA = TEAMS[a], tB = TEAMS[b];
  const result = document.getElementById('simResult');
  result.innerHTML = `
    <div class="sim-score">
      <span class="a">${tA.flag} ${avgA}</span>
      <span class="sep">:</span>
      <span class="b">${avgB} ${tB.flag}</span>
    </div>
    <div style="text-align:center;color:var(--text-dim);font-size:13px;">1000 次模拟平均比分</div>
    <div class="sim-bars">
      <div class="sim-bar win">
        <div class="sim-bar-label">${tA.zh} 胜</div>
        <div class="sim-bar-val">${(win/10).toFixed(1)}%</div>
      </div>
      <div class="sim-bar draw">
        <div class="sim-bar-label">平局</div>
        <div class="sim-bar-val">${(draw/10).toFixed(1)}%</div>
      </div>
      <div class="sim-bar loss">
        <div class="sim-bar-label">${tB.zh} 胜</div>
        <div class="sim-bar-val">${(loss/10).toFixed(1)}%</div>
      </div>
    </div>
  `;
  result.classList.add('show');
}
function initSimulator() {
  const opts = Object.values(TEAMS)
    .sort((a,b) => a.zh.localeCompare(b.zh, 'zh-CN'))
    .map(t => `<option value="${t.name}">${t.flag} ${t.zh}</option>`).join('');
  document.getElementById('simA').innerHTML = opts;
  document.getElementById('simB').innerHTML = opts;
  // 默认选两个夺冠热门
  document.getElementById('simA').value = 'Spain';
  document.getElementById('simB').value = 'Argentina';
  document.getElementById('simBtn').addEventListener('click', runSim);
}

// ============= 12 小组卡片 =============
function renderGroups() {
  const grid = document.getElementById('groupsGrid');
  grid.innerHTML = Object.entries(GROUPS).map(([letter, teamList]) => {
    const sortedTeams = [...teamList].sort((a,b) => TEAMS[b].p_advance_r32 - TEAMS[a].p_advance_r32);
    return `
      <div class="group-card">
        <h3>GROUP ${letter}</h3>
        ${sortedTeams.map(name => {
          const t = TEAMS[name];
          return `
            <div class="group-team" data-team="${t.name}">
              <span class="gflag">${t.flag}</span>
              <span class="gname">${t.zh}</span>
              <span class="gelo">${t.elo}</span>
              <span class="gprob">${(t.p_advance_r32*100).toFixed(0)}%</span>
            </div>`;
        }).join('')}
      </div>
    `;
  }).join('');
  grid.querySelectorAll('.group-team').forEach(el => {
    el.addEventListener('click', () => openModal(el.dataset.team));
  });
}

// ============= 32 强 Bracket (双向对称, 决赛居中) =============
function renderBracket() {
  // 第 1 轮: R32 pairs from Python (按预测晋级)
  // 后续轮: 用 Elo 概率决定胜者预测
  function pickWinner(a, b) {
    const eA = TEAMS[a].elo, eB = TEAMS[b].elo;
    const pA = 1 / (1 + Math.pow(10, -(eA-eB)/400));
    return { winner: pA >= 0.5 ? a : b, pA };
  }
  function teamRow(code, isWinner, p) {
    const t = TEAMS[code];
    return `<div class="br-team ${isWinner?'winner':''}" data-team="${code}">
        <span class="bname"><span class="bflag">${t.flag}</span>${t.zh}</span>
        <span class="bprob">${Math.round(p*100)}%</span>
      </div>`;
  }
  function matchHTML(a, b) {
    const { winner, pA } = pickWinner(a, b);
    const tA = TEAMS[a], tB = TEAMS[b];
    return `<div class="br-match" title="${tA.zh} ${Math.round(pA*100)}% · ${tB.zh} ${Math.round((1-pA)*100)}%">
        ${teamRow(a, winner===a, pA)}
        ${teamRow(b, winner===b, 1-pA)}
      </div>`;
  }
  // 把一组对阵跑到底, 返回每一轮的 pairs + 最终晋级者
  function pairUp(winners) {
    const out = [];
    for (let i = 0; i < winners.length; i += 2) out.push([winners[i], winners[i+1]]);
    return out;
  }
  function advance(pairs) { return pairs.map(p => pickWinner(p[0], p[1]).winner); }
  function runHalf(r32pairs) {
    const r16 = pairUp(advance(r32pairs));   // 8 → 4 场
    const qf  = pairUp(advance(r16));         // 4 → 2 场
    const sf  = pairUp(advance(qf));          // 2 → 1 场
    const finalist = advance(sf)[0];          // → 1 队
    return { r32: r32pairs, r16, qf, sf, finalist };
  }

  // 16 场 R32 对半分: 前 8 走左路, 后 8 走右路
  const mid = R32_PAIRS.length / 2;
  const L = runHalf(R32_PAIRS.slice(0, mid));
  const R = runHalf(R32_PAIRS.slice(mid));
  const finalPick = pickWinner(L.finalist, R.finalist);
  const champion = finalPick.winner;

  const col = (label, pairs, side) => `
    <div class="br-col ${side}">
      <div class="br-col-h">${label}</div>
      <div class="br-col-body">${pairs.map(p => matchHTML(p[0], p[1])).join('')}</div>
    </div>`;

  const leftCols =
    col('R32', L.r32, 'left') + col('R16', L.r16, 'left') +
    col('8强', L.qf, 'left')  + col('4强', L.sf, 'left');
  const rightCols =
    col('4强', R.sf, 'right') + col('8强', R.qf, 'right') +
    col('R16', R.r16, 'right') + col('R32', R.r32, 'right');

  const centerCol = `
    <div class="br-col center">
      <div class="br-col-h" style="color:var(--gold)">决赛</div>
      <div class="br-col-body">
        <div class="br-champ">
          <div class="bc-trophy">🏆</div>
          <div class="bc-flag">${TEAMS[champion].flag}</div>
          <div class="bc-name">${TEAMS[champion].zh}</div>
          <div class="bc-tag">PREDICTED CHAMPION</div>
        </div>
        <div class="br-match final" title="决赛">
          ${teamRow(L.finalist, champion===L.finalist, finalPick.pA)}
          ${teamRow(R.finalist, champion===R.finalist, 1-finalPick.pA)}
        </div>
      </div>
    </div>`;

  document.getElementById('bracket').innerHTML = leftCols + centerCol + rightCols;

  // bracket 点击也能打开 modal
  document.querySelectorAll('.br-team').forEach(el => {
    el.addEventListener('click', () => openModal(el.dataset.team));
  });
}

// ============= 关键比赛 + 时区 =============
function formatTime(utcStr, tz) {
  const d = new Date(utcStr);
  const offset = TZ_OFFSET[tz];
  const local = new Date(d.getTime() + offset * 3600 * 1000);
  const hh = String(local.getUTCHours()).padStart(2,'0');
  const mm = String(local.getUTCMinutes()).padStart(2,'0');
  const dateStr = `${local.getUTCFullYear()}-${String(local.getUTCMonth()+1).padStart(2,'0')}-${String(local.getUTCDate()).padStart(2,'0')}`;
  return { time: `${hh}:${mm}`, date: dateStr };
}
function renderMatches() {
  const rows = document.getElementById('kmRows');
  rows.innerHTML = MATCHES.map(m => {
    const t = formatTime(m.utc, CURRENT_TZ);
    return `
      <div class="km-row">
        <div><span class="km-tag">${m.tag}</span></div>
        <div class="km-match">${m.match}</div>
        <div class="km-time">${t.time}</div>
        <div class="km-date">${t.date}<br><span style="font-size:11px;">${TZ_LABEL[CURRENT_TZ]}时间</span></div>
        <div class="km-venue">${m.venue}</div>
      </div>
    `;
  }).join('');
}

// ============= 小组赛实况 + 实时积分榜 =============
function renderStandings() {
  const grid = document.getElementById('standingsGrid');
  const entries = Object.entries(STANDINGS);
  if (!entries.length) { grid.innerHTML = ''; return; }
  grid.innerHTML = entries.map(([letter, rows]) => `
    <div class="st-card">
      <h3>GROUP ${letter}</h3>
      <div class="st-row st-head">
        <span class="st-pos">#</span><span>球队</span><span>赛</span><span>胜</span><span>平</span><span>负</span><span>净</span><span class="st-pts">分</span>
      </div>
      ${rows.map((s,i) => {
        const t = TEAMS[s.team] || {};
        return `<div class="st-row ${i<2?'adv':''}" data-team="${s.team}">
          <span class="st-pos">${i+1}</span>
          <span class="st-name"><span class="flag">${t.flag||''}</span>${s.zh}</span>
          <span>${s.played}</span><span>${s.win}</span><span>${s.draw}</span><span>${s.loss}</span>
          <span>${s.gd>0?'+':''}${s.gd}</span><span class="st-pts">${s.pts}</span>
        </div>`;
      }).join('')}
    </div>
  `).join('');
  grid.querySelectorAll('.st-row[data-team]').forEach(el => {
    el.addEventListener('click', () => openModal(el.dataset.team));
  });
}
function renderLiveScores() {
  const box = document.getElementById('liveScores');
  const fxs = Object.values(FIXTURES).filter(f => f.stage === 'group');
  if (!fxs.length) { box.innerHTML = '<div class="ls-empty">赛程加载中…</div>'; return; }
  const finishedCount = Object.keys(RESULTS).length;
  let html = '';
  if (!finishedCount) {
    html += '<div class="ls-note">⏳ 小组赛尚未开赛 — 揭幕战 6/11 墨西哥 vs 南非。下方为完整赛程,开赛后逐场填入真实比分,积分榜与各处概率随之刷新。</div>';
  }
  [1,2,3].forEach(md => {
    const list = fxs.filter(f => f.matchday === md)
                    .sort((a,b) => a.group.localeCompare(b.group) || a.match_id.localeCompare(b.match_id));
    if (!list.length) return;
    html += `<div class="ls-md">第 ${md} 轮</div><div class="ls-grid">`;
    list.forEach(f => {
      const r = RESULTS[f.match_id];
      const th = TEAMS[f.home] || {}, ta = TEAMS[f.away] || {};
      if (r && r.status === 'finished') {
        const hw = r.home_goals > r.away_goals, aw = r.away_goals > r.home_goals;
        html += `<div class="ls-match done">
          <span class="ls-team ${hw?'w':''}">${th.flag||''} ${th.zh||f.home}</span>
          <span class="ls-score">${r.home_goals}–${r.away_goals}</span>
          <span class="ls-team r ${aw?'w':''}">${ta.zh||f.away} ${ta.flag||''}</span>
          <span class="ls-grp">${f.group}组</span>
        </div>`;
      } else {
        html += `<div class="ls-match">
          <span class="ls-team">${th.flag||''} ${th.zh||f.home}</span>
          <span class="ls-score vs">vs</span>
          <span class="ls-team r">${ta.zh||f.away} ${ta.flag||''}</span>
          <span class="ls-grp">${f.group}组 · ${f.date.slice(5)}</span>
        </div>`;
      }
    });
    html += '</div>';
  });
  box.innerHTML = html;
}
function initTZ() {
  document.querySelectorAll('.tz-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tz-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      CURRENT_TZ = btn.dataset.tz;
      renderMatches();
    });
  });
}

// ============= 初始化 =============
renderTopGrid();
initSimulator();
renderGroups();
renderBracket();
renderMatches();
renderLiveScores();
renderStandings();
initTZ();

// 初次加载: 卡片进度条带动画
setTimeout(() => {
  document.querySelectorAll('.tc-bar-fill').forEach(el => {
    el.style.transition = 'width 1s cubic-bezier(0.34, 1.56, 0.64, 1)';
  });
}, 100);
</script>
</body>
</html>
"""

# 替换数据占位符
html = html.replace("__TEAMS_JSON__", teams_json)
html = html.replace("__GROUPS_JSON__", groups_json)
html = html.replace("__MATCHES_JSON__", matches_json)
html = html.replace("__R32_PAIRS_JSON__", r32_pairs_json)
html = html.replace("__STANDINGS_JSON__", standings_json)
html = html.replace("__FIXTURES_JSON__", fixtures_json)
html = html.replace("__RESULTS_JSON__", results_json)
html = html.replace("__PHASE_LABEL__", phase_label)
html = html.replace("__UPDATED_AT__", updated_at)

out = DESKTOP / "2026世界杯观赛指南.html"
out.write_text(html, encoding="utf-8")
print(f"✅ v2 指南已生成: {out}")
print(f"   大小: {len(html):,} 字节")
print(f"   互动: 球队详情卡 / 对阵模拟器 / 32强Bracket / 时区切换")
