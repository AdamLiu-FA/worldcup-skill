"""蒙特卡洛模拟 2026 世界杯，输出每队夺冠/晋级各轮概率。

模型:
  - 单场进球: Poisson 抽样, mu 由 Elo 差和基准进球数推导
  - 平均每场总进球 ~2.5, 每 200 Elo 差 ~ 1 净球
  - 小组赛: 严格 6 场, 按积分/净胜球/进球数排序, 前 2 + 全局 8 个最佳第三晋级
  - 淘汰赛: 32 强按合理种子配对 (1st vs 3rd 或 2nd), 单淘汰

  开赛后: data/fixtures.json + data/results.json 存在时, 已结束比赛固定为真实比分,
          只对未踢场次蒙特卡洛; 顺带产出 data/standings.json 真实小组积分榜。
"""
from __future__ import annotations  # 兼容 Python 3.9 的 tuple[..]/list[..] 注解
import json
import math
import random
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
N_SIMS = 10000
CN_TZ = timezone(timedelta(hours=8))

teams = json.loads((DATA_DIR / "teams.json").read_text())
groups = json.loads((DATA_DIR / "groups.json").read_text())


def load_fixtures() -> dict:
    p = DATA_DIR / "fixtures.json"
    return json.loads(p.read_text()) if p.exists() else {}


def load_real_results() -> dict:
    """只取 status==finished 的真实比分; 文件缺失/空 → 退化为纯先验预测。"""
    p = DATA_DIR / "results.json"
    if not p.exists():
        return {}
    try:
        doc = json.loads(p.read_text())
    except (ValueError, OSError):
        return {}
    return {mid: r for mid, r in doc.get("results", {}).items()
            if r.get("status") == "finished"}


def build_known_scores(fixtures: dict, real_results: dict) -> dict:
    """group -> {(home, away): (home_goals, away_goals)} (有向, 进球对上主客)。"""
    known = {g: {} for g in groups}
    for mid, r in real_results.items():
        fx = fixtures.get(mid)
        if not fx:
            continue
        known.setdefault(fx["group"], {})[(fx["home"], fx["away"])] = (
            r["home_goals"], r["away_goals"])
    return known


fixtures = load_fixtures()
real_results = load_real_results()
known_scores = build_known_scores(fixtures, real_results)


def expected_goals(elo_a: float, elo_b: float) -> tuple[float, float]:
    """根据 Elo 差返回 (mu_a, mu_b) Poisson 进球率"""
    diff = (elo_a - elo_b) / 200.0
    total = 2.5
    mu_a = max(0.15, (total + diff) / 2)
    mu_b = max(0.15, (total - diff) / 2)
    return mu_a, mu_b


def simulate_match(team_a: str, team_b: str) -> tuple[int, int]:
    mu_a, mu_b = expected_goals(teams[team_a]["elo"], teams[team_b]["elo"])
    return _poisson(mu_a), _poisson(mu_b)


def _poisson(lam: float) -> int:
    """Knuth Poisson"""
    L = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        k += 1
        p *= random.random()
        if p <= L:
            return k - 1


def simulate_knockout(team_a: str, team_b: str) -> str:
    """淘汰赛: 90 分钟平就抽 60/40 (高 Elo 占优, 简化点球)"""
    ga, gb = simulate_match(team_a, team_b)
    if ga == gb:
        # 点球: Elo 差影响小
        ea, eb = teams[team_a]["elo"], teams[team_b]["elo"]
        p = 1 / (1 + 10 ** (-(ea - eb) / 800))  # 800 让差距压缩
        return team_a if random.random() < p else team_b
    return team_a if ga > gb else team_b


def simulate_group(group_teams: list[str], known: dict) -> list[tuple[str, int, int, int]]:
    """返回按排名排序的 [(team, pts, gd, gf)]。known 里已结束的场次用真实比分。"""
    stats = {t: [0, 0, 0] for t in group_teams}  # pts, gd, gf
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = group_teams[i], group_teams[j]
            if (a, b) in known:          # 已结束: 固定真实比分, 不抽随机数
                ga, gb = known[(a, b)]
            elif (b, a) in known:
                gb, ga = known[(b, a)]
            else:                        # 未踢: 蒙特卡洛
                ga, gb = simulate_match(a, b)
            stats[a][1] += ga - gb
            stats[a][2] += ga
            stats[b][1] += gb - ga
            stats[b][2] += gb
            if ga > gb:
                stats[a][0] += 3
            elif gb > ga:
                stats[b][0] += 3
            else:
                stats[a][0] += 1
                stats[b][0] += 1
    ranked = sorted(
        [(t, s[0], s[1], s[2]) for t, s in stats.items()],
        key=lambda x: (-x[1], -x[2], -x[3], random.random()),
    )
    return ranked


def run_one_simulation() -> dict:
    """跑一次完整赛事, 返回每队达到的最高轮次"""
    reached = {}  # team -> max stage (group=0, R32=1, R16=2, QF=3, SF=4, F=5, Champion=6)
    for t in teams:
        reached[t] = 0

    # 小组赛
    first_place, second_place, third_place = [], [], []
    for g, group_teams in groups.items():
        ranked = simulate_group(group_teams, known_scores.get(g, {}))
        first_place.append((g, ranked[0]))
        second_place.append((g, ranked[1]))
        third_place.append((g, ranked[2]))

    # 选 8 个最佳第三 (按 pts, gd, gf)
    third_place.sort(key=lambda x: (-x[1][1], -x[1][2], -x[1][3], random.random()))
    qualified_thirds = third_place[:8]

    # 32 强: 12 + 12 + 8 = 32
    r32_teams = (
        [t[0] for _, t in first_place]
        + [t[0] for _, t in second_place]
        + [t[0] for _, t in qualified_thirds]
    )
    for t in r32_teams:
        reached[t] = 1

    # 简化 bracket: 按 Elo 高低交替配对 (高 vs 低), 同组的尽量避开
    # TODO(开赛后): 小组赛已接真实比分; 淘汰赛对阵/结果仍为模型先验,
    #               待 6/28 小组赛收官、真实 32 强名单确定后另接。
    sorted_by_elo = sorted(r32_teams, key=lambda t: -teams[t]["elo"])
    high, low = sorted_by_elo[:16], list(reversed(sorted_by_elo[16:]))
    pairs = list(zip(high, low))

    # R32 → R16
    r16 = [simulate_knockout(a, b) for a, b in pairs]
    for t in r16:
        reached[t] = 2

    # R16 → QF (随机配对)
    random.shuffle(r16)
    qf = [simulate_knockout(r16[i], r16[i + 1]) for i in range(0, 16, 2)]
    for t in qf:
        reached[t] = 3

    # QF → SF
    random.shuffle(qf)
    sf = [simulate_knockout(qf[i], qf[i + 1]) for i in range(0, 8, 2)]
    for t in sf:
        reached[t] = 4

    # SF → F
    random.shuffle(sf)
    final = [simulate_knockout(sf[i], sf[i + 1]) for i in range(0, 4, 2)]
    for t in final:
        reached[t] = 5

    # F → Champion
    champion = simulate_knockout(final[0], final[1])
    reached[champion] = 6

    return reached


def compute_standings(groups: dict, fixtures: dict, real_results: dict) -> dict:
    """从真实赛果算各组实时积分榜 (只统计已结束比赛, 稳定排序、不引入随机)。"""
    out = {}
    for g, group_teams in groups.items():
        st = {t: {"team": t, "zh": teams[t]["zh"], "played": 0, "win": 0,
                  "draw": 0, "loss": 0, "gf": 0, "ga": 0, "gd": 0, "pts": 0}
              for t in group_teams}
        for mid, r in real_results.items():
            fx = fixtures.get(mid)
            if not fx or fx["group"] != g:
                continue
            h, a = fx["home"], fx["away"]
            hg, ag = r["home_goals"], r["away_goals"]
            if h not in st or a not in st:
                continue
            for t, gf, gaa in ((h, hg, ag), (a, ag, hg)):
                st[t]["played"] += 1
                st[t]["gf"] += gf
                st[t]["ga"] += gaa
                st[t]["gd"] = st[t]["gf"] - st[t]["ga"]
            if hg > ag:
                st[h]["win"] += 1
                st[h]["pts"] += 3
                st[a]["loss"] += 1
            elif ag > hg:
                st[a]["win"] += 1
                st[a]["pts"] += 3
                st[h]["loss"] += 1
            else:
                st[h]["draw"] += 1
                st[a]["draw"] += 1
                st[h]["pts"] += 1
                st[a]["pts"] += 1
        out[g] = sorted(st.values(),
                        key=lambda s: (-s["pts"], -s["gd"], -s["gf"], s["team"]))
    return out


def main():
    random.seed(42)  # 固定种子: 同一份 results.json 输入可复现
    print(f"运行 {N_SIMS} 次蒙特卡洛模拟...")
    # 统计每队达到各轮的次数
    stage_counts = {t: [0] * 7 for t in teams}  # idx = stage reached or higher

    for n in range(N_SIMS):
        if (n + 1) % 1000 == 0:
            print(f"  {n + 1}/{N_SIMS}")
        result = run_one_simulation()
        for t, stage in result.items():
            for s in range(stage + 1):  # 达到 stage 也算达到所有更早的 stage
                stage_counts[t][s] += 1

    # 计算概率
    predictions = {}
    for t, counts in stage_counts.items():
        predictions[t] = {
            "team": t,
            "zh": teams[t]["zh"],
            "group": teams[t]["group"],
            "elo": teams[t]["elo"],
            "p_advance_r32": counts[1] / N_SIMS,
            "p_r16": counts[2] / N_SIMS,
            "p_qf": counts[3] / N_SIMS,
            "p_sf": counts[4] / N_SIMS,
            "p_final": counts[5] / N_SIMS,
            "p_champion": counts[6] / N_SIMS,
        }

    out = DATA_DIR / "predictions.json"
    out.write_text(json.dumps(predictions, ensure_ascii=False, indent=2))
    print(f"\n落盘 {out}")

    # 真实小组积分榜 (已发生的事实, 区别于上面含未来的概率)
    standings_doc = {
        "updated_at": datetime.now(CN_TZ).isoformat(timespec="seconds"),
        "tournament_started": len(real_results) > 0,
        "groups": compute_standings(groups, fixtures, real_results),
    }
    (DATA_DIR / "standings.json").write_text(
        json.dumps(standings_doc, ensure_ascii=False, indent=2))
    print(f"落盘 standings.json (已结束 {len(real_results)} 场, "
          f"赛事{'已' if real_results else '未'}开打)")

    # 打印夺冠概率前 15
    ranked = sorted(predictions.values(), key=lambda x: -x["p_champion"])
    print("\n夺冠概率 TOP 15:")
    print(f"{'排名':<4}{'球队':<14}{'小组':<5}{'Elo':<6}{'出线':<8}{'8强':<8}{'4强':<8}{'夺冠':<8}")
    for i, p in enumerate(ranked[:15], 1):
        print(
            f"{i:<4}{p['zh']:<12}{p['group']:<5}{p['elo']:<6}"
            f"{p['p_advance_r32']*100:>5.1f}%  {p['p_qf']*100:>5.1f}%  "
            f"{p['p_sf']*100:>5.1f}%  {p['p_champion']*100:>5.2f}%"
        )


if __name__ == "__main__":
    main()
