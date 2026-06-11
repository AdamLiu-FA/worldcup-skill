"""抓取 2026 世界杯所有基础数据，落到 data/ 目录。"""
import json
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


# 12 个小组（来自维基百科 2025-12-05 抽签结果，国家名用 eloratings.net 的拼写习惯对齐）
GROUPS = {
    "A": ["Mexico", "South Africa", "South Korea", "Czech Republic"],
    "B": ["Canada", "Bosnia and Herzegovina", "Qatar", "Switzerland"],
    "C": ["Brazil", "Morocco", "Haiti", "Scotland"],
    "D": ["United States", "Paraguay", "Australia", "Turkey"],
    "E": ["Germany", "Curacao", "Ivory Coast", "Ecuador"],
    "F": ["Netherlands", "Japan", "Sweden", "Tunisia"],
    "G": ["Belgium", "Egypt", "Iran", "New Zealand"],
    "H": ["Spain", "Cape Verde", "Saudi Arabia", "Uruguay"],
    "I": ["France", "Senegal", "Iraq", "Norway"],
    "J": ["Argentina", "Algeria", "Austria", "Jordan"],
    "K": ["Portugal", "DR Congo", "Uzbekistan", "Colombia"],
    "L": ["England", "Croatia", "Ghana", "Panama"],
}

# 中文名映射（用于指南排版）
ZH_NAMES = {
    "Mexico": "墨西哥", "South Africa": "南非", "South Korea": "韩国", "Czech Republic": "捷克",
    "Canada": "加拿大", "Bosnia and Herzegovina": "波黑", "Qatar": "卡塔尔", "Switzerland": "瑞士",
    "Brazil": "巴西", "Morocco": "摩洛哥", "Haiti": "海地", "Scotland": "苏格兰",
    "United States": "美国", "Paraguay": "巴拉圭", "Australia": "澳大利亚", "Turkey": "土耳其",
    "Germany": "德国", "Curacao": "库拉索", "Ivory Coast": "科特迪瓦", "Ecuador": "厄瓜多尔",
    "Netherlands": "荷兰", "Japan": "日本", "Sweden": "瑞典", "Tunisia": "突尼斯",
    "Belgium": "比利时", "Egypt": "埃及", "Iran": "伊朗", "New Zealand": "新西兰",
    "Spain": "西班牙", "Cape Verde": "佛得角", "Saudi Arabia": "沙特阿拉伯", "Uruguay": "乌拉圭",
    "France": "法国", "Senegal": "塞内加尔", "Iraq": "伊拉克", "Norway": "挪威",
    "Argentina": "阿根廷", "Algeria": "阿尔及利亚", "Austria": "奥地利", "Jordan": "约旦",
    "Portugal": "葡萄牙", "DR Congo": "刚果（金）", "Uzbekistan": "乌兹别克斯坦", "Colombia": "哥伦比亚",
    "England": "英格兰", "Croatia": "克罗地亚", "Ghana": "加纳", "Panama": "巴拿马",
}

# eloratings.net 队名差异修正
ELO_ALIAS = {
    "South Korea": "Korea",
    "DR Congo": "DR Congo",
    "United States": "USA",
    "Bosnia and Herzegovina": "Bosnia",
    "Czech Republic": "Czechia",
    "Saudi Arabia": "Saudi Arabia",
    "New Zealand": "New Zealand",
    "Cape Verde": "Cape Verde",
    "Ivory Coast": "Cote d'Ivoire",
    "Curacao": "Curaçao",
}

# 历史夺冠次数（用于 prior）
HISTORICAL_TITLES = {
    "Brazil": 5, "Germany": 4, "Italy": 4, "Argentina": 3,
    "France": 2, "Uruguay": 2, "England": 1, "Spain": 1,
}


def fetch_elo_ratings() -> dict:
    """从 eloratings.net 抓所有国家的当前 Elo 评分"""
    # 国家代码 → 国家名
    teams_tsv = fetch("https://www.eloratings.net/en.teams.tsv")
    code_to_name = {}
    for line in teams_tsv.strip().split("\n"):
        parts = line.split("\t")
        if len(parts) >= 2 and not parts[0].endswith("_loc"):
            code_to_name[parts[0]] = parts[1]

    # World.tsv: rank | rank | code | elo | ...
    world_tsv = fetch("https://www.eloratings.net/World.tsv")
    name_to_elo = {}
    for line in world_tsv.strip().split("\n"):
        parts = line.split("\t")
        if len(parts) >= 4:
            code = parts[2]
            try:
                elo = int(parts[3])
            except ValueError:
                continue
            name = code_to_name.get(code)
            if name:
                name_to_elo[name] = elo
    return name_to_elo


def get_team_elo(team: str, elo_map: dict) -> int:
    """带别名解析"""
    if team in elo_map:
        return elo_map[team]
    alias = ELO_ALIAS.get(team)
    if alias and alias in elo_map:
        return elo_map[alias]
    # 模糊匹配
    for k in elo_map:
        if team.lower() in k.lower() or k.lower() in team.lower():
            return elo_map[k]
    print(f"[warn] {team} 未找到 Elo，用默认 1500")
    return 1500


# FIFA 排名（2026-04-01 官方版，来自 Wikipedia FIFA Men's World Ranking 页面）
FIFA_RANKINGS = {
    "France": (1, 1877.32), "Spain": (2, 1876.4), "Argentina": (3, 1874.81),
    "England": (4, 1825.97), "Portugal": (5, 1763.83), "Brazil": (6, 1761.16),
    "Netherlands": (7, 1757.87), "Morocco": (8, 1755.87), "Belgium": (9, 1734.71),
    "Germany": (10, 1730.37), "Croatia": (11, 1717.07), "Colombia": (13, 1693.09),
    "Senegal": (14, 1688.99), "Mexico": (15, 1681.03), "United States": (16, 1673.13),
    "Uruguay": (17, 1673.07), "Japan": (18, 1660.43), "Switzerland": (19, 1649.4),
    # 21-50 名估算（无官方公开就按 Elo 推断 rank）
}


def main():
    print("[1/3] 抓 Elo 评分...")
    elo_map = fetch_elo_ratings()
    print(f"    拿到 {len(elo_map)} 个国家")

    print("[2/3] 整合 48 支球队数据...")
    teams = {}
    for group, team_list in GROUPS.items():
        for team in team_list:
            elo = get_team_elo(team, elo_map)
            fifa_rank, fifa_pts = FIFA_RANKINGS.get(team, (None, None))
            teams[team] = {
                "name": team,
                "zh": ZH_NAMES.get(team, team),
                "group": group,
                "elo": elo,
                "fifa_rank": fifa_rank,
                "fifa_points": fifa_pts,
                "historical_titles": HISTORICAL_TITLES.get(team, 0),
            }

    print("[3/3] 落盘 data/teams.json + data/groups.json")
    (DATA_DIR / "teams.json").write_text(
        json.dumps(teams, ensure_ascii=False, indent=2)
    )
    (DATA_DIR / "groups.json").write_text(
        json.dumps(GROUPS, ensure_ascii=False, indent=2)
    )

    # 打印按 Elo 排名前 12
    print("\n按 Elo 排名前 12（用于校验）:")
    top = sorted(teams.values(), key=lambda t: -t["elo"])[:12]
    for i, t in enumerate(top, 1):
        print(f"  {i:2d}. {t['zh']:12s} ({t['name']:20s}) Elo {t['elo']}  小组 {t['group']}")


if __name__ == "__main__":
    main()
