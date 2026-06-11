-- ============================================================
-- 2026 世界杯 · 把「北京时间适合观看」的场次写进 iCloud 日历
-- 每场带赛前 30 分钟提醒，iCloud 账户下的日历会自动同步到 iPhone
-- 运行： osascript "添加世界杯日历.applescript"
-- 首次运行会弹出「"终端" 想要控制 "日历"」授权 —— 点【好】即可
-- 可重复运行（会先清掉旧的同名日历，方便多次重录）
-- ============================================================

set calName to "🏆 2026 世界杯"

-- 时间均为北京时间（本机时区）。{标题, 年, 月, 日, 时, 分, 时长分钟, 地点, 备注}
set theMatches to {¬
	{"⚽ 科特迪瓦 vs 厄瓜多尔｜E组", 2026, 6, 15, 7, 0, 120, "Lincoln Financial Field, 费城", "黑马厄瓜多尔登场（Elo 1935，反超德国）· 北京时间 07:00 开球"}, ¬
	{"⚽ 沙特 vs 乌拉圭｜H组", 2026, 6, 16, 6, 0, 120, "Hard Rock Stadium, 迈阿密", "乌拉圭世界杯首战 · 北京时间 06:00 开球"}, ¬
	{"⚽ 阿根廷 vs 阿尔及利亚｜J组", 2026, 6, 17, 9, 0, 120, "Arrowhead Stadium, 堪萨斯城", "梅西世界杯首战 · 卫冕冠军揭幕 · 北京时间 09:00"}, ¬
	{"⚽ 乌兹别克斯坦 vs 哥伦比亚｜K组", 2026, 6, 18, 10, 0, 120, "Estadio Azteca, 墨西哥城", "哥伦比亚黄金一代首秀 · 阿兹特克球场 · 北京时间 10:00"}, ¬
	{"⚽ 墨西哥 vs 韩国｜A组", 2026, 6, 19, 9, 0, 120, "Estadio Akron, 瓜达拉哈拉", "东道主墨西哥 vs 孙兴慜的韩国 · 北京时间 09:00"}, ¬
	{"🔥 挪威 vs 塞内加尔｜I组(死亡之组)", 2026, 6, 23, 8, 0, 120, "MetLife Stadium, 新泽西", "死亡之组出线生死战 · 哈兰德 vs 非洲雄狮 · 含金量 81 · 北京时间 08:00"}, ¬
	{"🔥 乌拉圭 vs 西班牙｜H组", 2026, 6, 27, 8, 0, 120, "Estadio Akron, 瓜达拉哈拉", "小组头名决战 · 卫冕大热西班牙遇南美铁血 · 含金量 78 · 北京时间 08:00"}, ¬
	{"🏆 哥伦比亚 vs 葡萄牙｜K组(必看)", 2026, 6, 28, 7, 30, 120, "Hard Rock Stadium, 迈阿密", "全场含金量 No.1（98）· C罗最后一舞 vs 哥伦比亚黄金一代 · 北京时间 07:30"} ¬
}

tell application "Calendar"
	-- 幂等：若已存在同名日历，先删掉旧的
	if (exists calendar calName) then delete calendar calName
	set newCal to make new calendar with properties {name:calName}
	repeat with m in theMatches
		set mm to contents of m
		set theStart to my makeDate(item 2 of mm, item 3 of mm, item 4 of mm, item 5 of mm, item 6 of mm)
		set theEnd to theStart + ((item 7 of mm) * minutes)
		tell newCal
			set ev to make new event with properties {summary:(item 1 of mm), start date:theStart, end date:theEnd, location:(item 8 of mm), description:(item 9 of mm)}
			tell ev to make new display alarm at end of display alarms with properties {trigger interval:-30}
		end tell
	end repeat
	set matchCount to (count of theMatches)
end tell

-- 主动触发一次同步
tell application "Calendar" to reload calendars
set summaryText to (matchCount as text) & " 场比赛已加入「" & calName & "」，均设赛前 30 分钟提醒"
display notification summaryText with title "🏆 2026 世界杯赛程已写入日历" subtitle "正在同步到 iCloud / iPhone"
return summaryText

-- 本机时区数值化构造日期，避开中文 macOS 的 date 字符串解析坑
on makeDate(y, mo, d, h, mi)
	set monthConstants to {January, February, March, April, May, June, July, August, September, October, November, December}
	set theDate to current date
	set day of theDate to 1
	set year of theDate to y
	set month of theDate to (item mo of monthConstants)
	set day of theDate to d
	set hours of theDate to h
	set minutes of theDate to mi
	set seconds of theDate to 0
	return theDate
end makeDate
