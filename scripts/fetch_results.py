"""抓取 2026 世界杯小组赛已结束比赛的真实比分，落盘 data/results.json。

数据源：维基百科各小组页面的 wikitext（?action=raw），解析 {{Football box}} 模板。
队伍用 FIFA 三字母代码识别（QAT/MEX/...），比分是 score 字段里的 en-dash 数字对。

设计要点：
  - 脆性兜底：抓取/解析失败绝不清空已有 results.json，只保留旧文件并告警。
  - 手填优先：results.json 里 source=="manual" 的条目，合并时永远覆盖抓取值。
  - 只认小组赛；淘汰赛对阵赛前无法确定，本期不抓。
"""
from __future__ import annotations
import json
import re
import subprocess
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SCRIPTS = ROOT / "scripts"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
GROUP_LETTERS = list("ABCDEFGHIJKL")
WIKI_RAW = "https://en.wikipedia.org/wiki/2026_FIFA_World_Cup_Group_{g}?action=raw"
CN_TZ = timezone(timedelta(hours=8))

# FIFA 三字母代码 → canonical 队名（对齐 fixtures.json / teams.json 的英文名）
CODE_TO_TEAM = {
    "MEX": "Mexico", "RSA": "South Africa", "KOR": "South Korea", "CZE": "Czech Republic",
    "CAN": "Canada", "BIH": "Bosnia and Herzegovina", "QAT": "Qatar", "SUI": "Switzerland",
    "BRA": "Brazil", "MAR": "Morocco", "HAI": "Haiti", "SCO": "Scotland",
    "USA": "United States", "PAR": "Paraguay", "AUS": "Australia", "TUR": "Turkey",
    "GER": "Germany", "CUW": "Curacao", "CIV": "Ivory Coast", "ECU": "Ecuador",
    "NED": "Netherlands", "JPN": "Japan", "SWE": "Sweden", "TUN": "Tunisia",
    "BEL": "Belgium", "EGY": "Egypt", "IRN": "Iran", "NZL": "New Zealand",
    "ESP": "Spain", "CPV": "Cape Verde", "KSA": "Saudi Arabia", "URU": "Uruguay",
    "FRA": "France", "SEN": "Senegal", "IRQ": "Iraq", "NOR": "Norway",
    "ARG": "Argentina", "ALG": "Algeria", "AUT": "Austria", "JOR": "Jordan",
    "POR": "Portugal", "COD": "DR Congo", "UZB": "Uzbekistan", "COL": "Colombia",
    "ENG": "England", "CRO": "Croatia", "GHA": "Ghana", "PAN": "Panama",
}

DASH = r"[–—\-]"  # en-dash / em-dash / hyphen


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def now_iso() -> str:
    return datetime.now(CN_TZ).isoformat(timespec="seconds")


def ensure_fixtures() -> dict:
    """缺 fixtures.json 才调 build_fixtures（幂等）。"""
    f = DATA_DIR / "fixtures.json"
    if not f.exists():
        subprocess.run(["python3", str(SCRIPTS / "build_fixtures.py")], check=True, cwd=ROOT)
    return json.loads(f.read_text())


def parse_football_boxes(wikitext: str) -> list:
    """从一页 wikitext 解析所有已结束比赛，返回 [(codeA, codeB, ga, gb), ...]。

    只取有合法比分的块；坏块/未结束（无比分）自动跳过，不抛异常。
    """
    out = []
    for part in wikitext.split("{{Football box")[1:]:
        # team1 / team2：flagg 模板里最后那个三字母代码（限定不跨行）
        m1 = re.search(r"\|\s*team1\s*=[^\n]*?\|([A-Z]{3})\}\}", part)
        m2 = re.search(r"\|\s*team2\s*=[^\n]*?\|([A-Z]{3})\}\}", part)
        ms = re.search(r"\|\s*score\s*=([^\n]*)", part)
        if not (m1 and m2 and ms):
            continue
        # 比分取 score 字段里最后一个 "数字-数字"（score link 锚点在前，比分在后）
        pairs = re.findall(r"(\d+)\s*" + DASH + r"\s*(\d+)", ms.group(1))
        if not pairs:
            continue  # 未结束 / 无比分
        ga, gb = int(pairs[-1][0]), int(pairs[-1][1])
        out.append((m1.group(1), m2.group(1), ga, gb))
    return out


def find_match(fixtures: dict, group: str, team_a: str, team_b: str):
    """在该组 fixtures 找对阵 {a,b} 的场次，返回 (match_id, swapped)。
    swapped=True 表示 team_a 实为客队（比分需对调）。"""
    for mid, fx in fixtures.items():
        if fx["group"] != group:
            continue
        if {fx["home"], fx["away"]} == {team_a, team_b}:
            return mid, (fx["home"] != team_a)
    return None, False


def scrape_group(group: str, fixtures: dict) -> dict:
    """抓单组，返回 {match_id: result}。异常向上抛由调用方按组兜底。"""
    wt = fetch(WIKI_RAW.format(g=group))
    found = {}
    for code_a, code_b, ga, gb in parse_football_boxes(wt):
        team_a, team_b = CODE_TO_TEAM.get(code_a), CODE_TO_TEAM.get(code_b)
        if not (team_a and team_b):
            print(f"   [warn] 组 {group}: 未识别代码 {code_a}/{code_b}，跳过该场")
            continue
        mid, swapped = find_match(fixtures, group, team_a, team_b)
        if not mid:
            print(f"   [warn] 组 {group}: {team_a} vs {team_b} 未匹配到赛程，跳过")
            continue
        fx = fixtures[mid]
        hg, ag = (gb, ga) if swapped else (ga, gb)
        found[mid] = {
            "match_id": mid, "home": fx["home"], "away": fx["away"],
            "home_goals": hg, "away_goals": ag,
            "status": "finished", "source": "wikipedia", "updated_at": now_iso(),
        }
    return found


def load_existing() -> dict:
    p = DATA_DIR / "results.json"
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text()).get("results", {})
    except (ValueError, OSError):
        return {}


def merge_results(scraped: dict, existing: dict) -> dict:
    """合并：手填(manual)条目永远覆盖抓取值。"""
    merged = dict(scraped)
    for mid, r in existing.items():
        if r.get("source") == "manual":
            merged[mid] = r
    return merged


def main() -> None:
    fixtures = ensure_fixtures()
    existing = load_existing()
    wiki_existing = {k: v for k, v in existing.items() if v.get("source") == "wikipedia"}

    scraped = {}
    ok_groups = 0
    for g in GROUP_LETTERS:
        try:
            found = scrape_group(g, fixtures)
            scraped.update(found)
            ok_groups += 1
            if found:
                print(f"   组 {g}: 抓到 {len(found)} 场已结束")
        except Exception as e:  # 单组失败只跳过该组，不影响其余
            print(f"   [warn] 组 {g} 抓取失败: {str(e)[:120]}")

    # 倒退保护：全失败 / 比已有更少 → 保留磁盘旧文件，绝不清空
    if ok_groups == 0:
        print("[!] 全部小组抓取失败，保留已有 results.json 不变。")
        return
    if len(scraped) < len(wiki_existing):
        print(f"[!] 抓到 {len(scraped)} 场 < 已有 {len(wiki_existing)} 场，疑似维基改版倒退，保留旧文件。")
        return

    manual = {k: v for k, v in existing.items() if v.get("source") == "manual"}
    merged = merge_results(scraped, existing)
    source = "mixed" if (manual and scraped) else ("manual" if manual else "wikipedia")

    doc = {
        "meta": {
            "source": source,
            "updated_at": now_iso(),
            "note": "小组赛真实比分；source=manual 的条目为手填，优先于抓取。",
        },
        "results": merged,
    }
    (DATA_DIR / "results.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2))
    finished = len(merged)
    print(f"落盘 results.json：{finished} 场已结束（抓取 {len(scraped)} + 手填 {len(manual)}），来源={source}")


if __name__ == "__main__":
    main()
