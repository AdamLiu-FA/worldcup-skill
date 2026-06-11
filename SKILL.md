---
name: 世界杯观赛指南
description: >
  一键生成 2026 世界杯单文件 HTML《私人观赛指南》（夺冠概率 TOP16 / 对阵模拟器 /
  32 强 Bracket / 时区切换，黑底·美加墨三色·金色·Bebas Neue 官方动感风），
  并把适合北京时间观看的关键场次同步进 iPhone 日历（iCloud，赛前 30 分钟提醒）。
  自带脚本 + 数据快照，离线即可出图，纯 Python 标准库无需安装依赖。
  触发词：「世界杯」「观赛指南」「世界杯日历」「同步世界杯到日历」「世界杯提醒」
argument-hint: "[生成指南 | 同步日历 | 刷新数据 | 自检 | 全套]"
---

# 世界杯观赛指南 Skill

给用户产出两样东西：
1. **桌面单文件 HTML 观赛指南** —— 落到 `~/Desktop/2026世界杯观赛指南.html`，双击即开，全程可点可拖（球队详情卡 / 对阵模拟器前端实时跑 1000 次 Poisson / 32 强 Bracket / 北京·美东·美中·美西时区切换）。
2. **iPhone 日历提醒** —— 把手挑的「北京时间适合看」的场次写进 iCloud 日历「🏆 2026 世界杯」，每场赛前 30 分钟提醒，自动同步到 iPhone。

本 skill **自带全部脚本和一份数据快照**，开箱即用、断网也能出指南。

---

## 前置条件

| 能力 | 要求 | 缺了会怎样 |
|---|---|---|
| 生成指南 | Python 3（标准库即可，**无需 pip 安装**） | 没 Python 跑不了；3.9 已兼容（脚本用了 `from __future__ import annotations`） |
| 同步日历 | **macOS** + 已登录 **iCloud** 账户的日历 App | 非 macOS 无法同步；没登 iCloud 则只在本机、不同步到 iPhone |
| 刷新数据 | 联网（eloratings.net / Wikipedia） | 断网时跳过刷新，直接用包内快照出图 |
| 字体 | 联网取 Google Fonts（Bebas Neue） | 断网降级到系统字体，不影响功能 |

---

## 第 0 步 · 先定位 skill 目录

所有脚本在本 SKILL.md 同目录的 `scripts/` 下，数据在 `data/` 下。先把目录绝对路径记到 `$SKILL`，后续命令都用它（**不要 `cd` 进去**，脚本靠自身路径找 `data/`，在哪跑都行）：

```bash
SKILL="$HOME/.claude/skills/世界杯观赛指南"   # 标准安装位置
[ -f "$SKILL/SKILL.md" ] || SKILL="$(dirname "$(find "$HOME/.claude" -name SKILL.md -path '*世界杯观赛指南*' 2>/dev/null | head -1)")"
echo "skill 目录: $SKILL"
```

---

## 意图路由

听用户怎么说，选对应动作；说不清或第一次用 → 走 **E 新手引导**。

| 用户的话 | 动作 |
|---|---|
| 「生成观赛指南」「出个 HTML」「看夺冠概率」 | **A** |
| 「同步到日历」「加到 iPhone 提醒」「世界杯日历」 | **B** |
| 「刷新一下」「更新数据」「重新算」 | **C** → 再 A |
| 「先测一下日历能不能写」「安全验证」 | **D** |
| 「帮我弄世界杯」「全套」「不知道怎么用」 | **E** |

---

### A · 生成观赛指南 HTML

```bash
python3 "$SKILL/scripts/predict.py"          # 10000 次蒙特卡洛 → predictions.json（约 5–10s）
python3 "$SKILL/scripts/generate_guide.py"   # 读数据 → 写桌面单文件 HTML
```

- 产物：`~/Desktop/2026世界杯观赛指南.html`（约 67KB，自包含，可直接发给别人）。
- 跑完告诉用户：**「已生成到桌面，双击打开，所有卡片/模拟器/Bracket 都能点。」**
- 想更快：只跑 `generate_guide.py`（用包内已算好的 `predictions.json` 快照，省掉蒙特卡洛）。

### B · 同步 iPhone 日历

```bash
osascript "$SKILL/添加世界杯日历.applescript"
```

- 首次运行 macOS 会弹「**“终端”想要控制“日历”**」→ **点【好】**（不点就写不进去）。提前提醒用户这一步。
- 脚本**幂等**：重跑会先删同名日历再重建，可以放心多次运行。
- 写完会弹通知「赛程已写入日历」，并主动触发一次 iCloud 同步 → 几秒后 iPhone 日历 App 里出现「🏆 2026 世界杯」，每场赛前 30 分钟响铃。
- 跑完告诉用户：**「8 场关键战已进日历，都设了赛前 30 分钟提醒，等 iCloud 同步过去手机就能看到。」**
- ⚠️ 若用户日历里**没有 iCloud 账户**（只有本地「On My Mac」），事件只在 Mac 本机、不会同步到 iPhone —— 提醒他去 系统设置 → Apple 账户 → iCloud 打开「日历」。

### C · 刷新数据（再生成指南）

```bash
python3 "$SKILL/scripts/fetch_data.py"      # 重抓 Elo + 球队数据
python3 "$SKILL/scripts/fetch_results.py"   # 抓小组赛真实比分（赛前为空很正常）
python3 "$SKILL/scripts/predict.py"         # 用真实比分固定已结束场次，只模拟未踢
python3 "$SKILL/scripts/generate_guide.py"  # 重生成桌面 HTML
```

- 任一步断网失败：跳过该步、沿用包内快照继续，**不会清空已有数据**（脚本有倒退保护）。
- 开赛后（6/11 起）才会有真实比分，指南里的实时积分榜与概率才会变；赛前刷新只是把 Elo 拉到最新。

### D · 只读自检（不写任何东西）

```bash
python3 "$SKILL/scripts/calendar_dry_run.py"
```

- 安全验证：能否读日历账户、能否读未来 7 天日程（标题已脱敏成 `[事件#N]`）、能否构造写入 payload。**`DRY_RUN=True`，绝不写入用户日历。**
- 适合在正式跑 B 之前、或用户担心权限时先跑一遍给他看「链路通了、没动你数据」。

### E · 新手引导（默认入口）

用户不确定时，按这个顺序带他走：

1. **确认环境**：`python3 --version`（要有）；`uname` 是不是 `Darwin`（日历功能需要 macOS）。
2. **先出指南**（无副作用、最有成就感）：跑 **A**，打开桌面 HTML 让他点两下感受互动。
3. **再问要不要进日历**：要的话先跑 **D** 自检让他安心，再跑 **B**；明确告诉他会弹一次「控制日历」授权要点【好】。
4. **收尾**：告诉他桌面 HTML 可以直接转发别人；日历会自动同步到 iPhone，赛前 30 分钟响。

---

## 维护 · 会过期的点（重要）

这套数据有时效，分享/复用时注意：

- **比赛清单是手工挑、写死的，且有两份**，赛程一变要手改：
  - iPhone 日历的 8 场 → 编辑 `添加世界杯日历.applescript` 顶部的 `theMatches`（北京时间、含金量是人工标的）。
  - 指南里的「关键场次」表 → 编辑 `scripts/generate_guide.py` 里的 `KEY_MATCHES`（UTC 时间，部分标了 TBD/估测）。
  - 两份**彼此独立、未接 `fixtures.json`**，改了一处不会自动同步另一处。
- **分组 / FIFA 排名 / 旗帜 / 中文名 / Elo 别名** 都是写死映射表，在 `scripts/fetch_data.py`（分组来自 2025-12 抽签）。
- **Bracket 是简化种子对阵，不是真 FIFA 对阵**（代码注释已说明）；淘汰赛真实名单要等小组赛 6/28 收官后另接。
- `data/` 是打包时的快照；想要最新概率就跑 **C** 刷新。

---

## 故障排查

| 现象 | 处理 |
|---|---|
| `python3: command not found` | 装 Python 3，或用 `python`；本 skill 不需要任何第三方包 |
| 日历没弹授权 / 写不进去 | 系统设置 → 隐私与安全性 → 自动化 → 勾选「终端 → 日历」；再跑一次 B |
| 事件没出现在 iPhone | 日历 App 用的是本地账户而非 iCloud → 见 B 的 ⚠️；或等 1–2 分钟 iCloud 同步 |
| 指南字体不是大字号 Bebas Neue | 断网取不到 Google Fonts，降级为系统字体，功能不受影响 |
| 刷新报网络错误 | 正常，脚本会跳过并沿用快照；联网后再跑 C |

---

## 分享给别人

整个 `世界杯观赛指南/` 文件夹就是完整 skill。打包发给别人：

```bash
cd "$HOME/.claude/skills" && zip -r 世界杯观赛指南.zip 世界杯观赛指南
```

对方解压到自己的 `~/.claude/skills/` 下，重启 Claude Code 即可用 `/世界杯观赛指南` 调用（日历功能仍需对方是 macOS + iCloud）。
