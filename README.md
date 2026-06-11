# 🏆 2026 世界杯观赛指南 · Claude Code Skill

一键产出两样东西：

- 📄 **桌面单文件 HTML 观赛指南** —— 夺冠概率 TOP16 / 对阵模拟器（前端实时跑 1000 次）/ 32 强 Bracket / 北京·美东·美中·美西时区切换。黑底·美加墨三色·金色·Bebas Neue 官方动感风，双击即开、全程可点可拖。
- 📅 **iPhone 日历提醒** —— 把适合北京时间观看的关键战写进 iCloud 日历，每场赛前 30 分钟响铃，自动同步到手机。

> 自带脚本 + 数据快照，**断网也能出指南**；纯 Python 标准库，**免安装任何依赖**。

---

## 安装（3 步，1 分钟）

**第 1 步 · 运行这行**
在 Claude Code 里说「帮我运行这个命令」，或行首加 `!` 直接发；也可以在「终端」App 里跑：

```bash
git clone https://github.com/AdamLiu-FA/worldcup-skill ~/.claude/skills/世界杯观赛指南
```

**第 2 步 · 重启 Claude Code** ⚠️
新 skill 是启动时扫描加载的，**不重启不会出现**——这步最容易忘。

**第 3 步 · 用它**
说一句「**世界杯**」或输入 `/世界杯观赛指南` 即可触发。

> 前提：机器要有 **git**（macOS 首次会提示装命令行工具，点同意即可）。出 HTML 指南要 **Python 3**；同步 iPhone 日历要 **macOS + 登录 iCloud**。
> 装过了想更新：别重复 clone，改用 `cd ~/.claude/skills/世界杯观赛指南 && git pull`。

### 更新（手动，二选一）

仓库里的 `data/` 是打包当时的**数据快照**，赛事进行中会过期。想要最新概率/比分，自己跑一下：

**① 抓实时数据、本地重算**（最新，不依赖作者）：
```bash
cd ~/.claude/skills/世界杯观赛指南
python3 scripts/fetch_data.py && python3 scripts/fetch_results.py && \
python3 scripts/predict.py && python3 scripts/generate_guide.py
```
或直接跟 Claude Code 说「**刷新世界杯数据再出指南**」。

**② 拉作者推送的更新**（拿到新代码/新快照）：
```bash
cd ~/.claude/skills/世界杯观赛指南 && git pull
```

---

## 用法

跟 Claude Code 说人话即可，它会自动选动作：

| 想要 | 这样说 |
|---|---|
| 出 HTML 指南 | 「帮我生成世界杯观赛指南」 |
| 加到 iPhone 日历 | 「把世界杯关键场次同步到日历」 |
| 用最新数据重算 | 「刷新世界杯数据再出指南」 |
| 第一次、不会用 | 「帮我弄一下世界杯」 |

HTML 落到**桌面** → `2026世界杯观赛指南.html`。详细说明见 [`使用说明.md`](使用说明.md)。

不装 Claude Code 也能命令行直跑：

```bash
cd ~/.claude/skills/世界杯观赛指南
python3 scripts/generate_guide.py        # 出桌面 HTML
osascript 添加世界杯日历.applescript      # 同步 iPhone 日历（macOS）
```

---

## 需要

| 功能 | 要求 |
|---|---|
| 出 HTML 指南 | Python 3（跨平台） |
| 同步 iPhone 日历 | macOS + 已登录 iCloud 的日历 |
| 拿最新数据 | 联网（断网用包内快照，照样出图） |

---

## 注意（会过期的点）

- 比赛清单是手工挑、写死的：日历场次在 `添加世界杯日历.applescript` 的 `theMatches`，指南关键场次在 `scripts/generate_guide.py` 的 `KEY_MATCHES`，赛程变了需手改。
- `data/` 是打包时的数据快照，想要最新概率跑一次「刷新数据」联网重算。淘汰赛 Bracket 为简化种子，非最终 FIFA 对阵。

数据源：eloratings.net（Elo）· Wikipedia（赛果）· FIFA 排名。仅供观赛娱乐参考。
