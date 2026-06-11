"""从 data/groups.json 派生 72 场小组赛赛程，落盘 data/fixtures.json。

fixtures 是确定性派生数据：只依赖分组 + FIFA 固定组内配对模板，
抽签不变就不必重生成。淘汰赛对阵依赖小组排名，赛前无法确定，本期不生成。
"""
from __future__ import annotations
import json
from datetime import date, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# FIFA 4 队小组固定配对模板（0-based = groups.json 里第 1/2/3/4 号队）
#   md1: 1v2, 3v4   md2: 1v3, 4v2   md3: 4v1, 2v3
PAIR_TEMPLATE = {
    1: [(0, 1), (2, 3)],
    2: [(0, 2), (3, 1)],
    3: [(3, 0), (1, 2)],
}

# 每个 matchday 的起始日期；同一 matchday 内按组序每 2 组排一天
MATCHDAY_START = {1: date(2026, 6, 11), 2: date(2026, 6, 17), 3: date(2026, 6, 23)}
GROUPS_PER_DAY = 2


def build_group_fixtures(groups: dict) -> dict:
    """展开 12 组 × 6 场 = 72 场，返回 {match_id: fixture}"""
    fixtures = {}
    for gi, (g, teams) in enumerate(sorted(groups.items())):
        for md, pairs in PAIR_TEMPLATE.items():
            for slot, (hi, ai) in enumerate(pairs, 1):
                mid = f"G{g}{md}{slot}"
                fixtures[mid] = {
                    "match_id": mid,
                    "stage": "group",
                    "group": g,
                    "matchday": md,
                    "home": teams[hi],
                    "away": teams[ai],
                    "date": (MATCHDAY_START[md] + timedelta(days=gi // GROUPS_PER_DAY)).isoformat(),
                }
    return fixtures


def main() -> None:
    groups = json.loads((DATA_DIR / "groups.json").read_text())
    fixtures = build_group_fixtures(groups)

    out = DATA_DIR / "fixtures.json"
    out.write_text(json.dumps(fixtures, ensure_ascii=False, indent=2))
    print(f"落盘 {out} ({len(fixtures)} 场)")

    # 自检：72 场 / 每组 6 场 / 每队 3 场 / 每对一次 / id 唯一
    assert len(fixtures) == 72, f"应有 72 场，实得 {len(fixtures)}"
    per_group = {}
    appearances = {}
    pair_seen = set()
    for f in fixtures.values():
        per_group[f["group"]] = per_group.get(f["group"], 0) + 1
        for t in (f["home"], f["away"]):
            appearances[t] = appearances.get(t, 0) + 1
        pair = (f["group"], frozenset((f["home"], f["away"])))
        assert pair not in pair_seen, f"重复对阵 {pair}"
        pair_seen.add(pair)
    assert all(v == 6 for v in per_group.values()), per_group
    assert all(v == 3 for v in appearances.values()), "有球队不是 3 场"
    assert len(set(fixtures)) == 72, "match_id 不唯一"
    print(f"自检通过：12 组各 6 场，48 队各 3 场，对阵无重复")

    # 打印 A 组供手核
    print("\nA 组赛程（手核）:")
    for mid in sorted(m for m in fixtures if m.startswith("GA")):
        f = fixtures[mid]
        print(f"  {mid}  md{f['matchday']}  {f['date']}  {f['home']} vs {f['away']}")


if __name__ == "__main__":
    main()
