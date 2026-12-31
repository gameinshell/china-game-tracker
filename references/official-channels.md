# Official Channels Ledger — Wave 1 Direct-Fetch Entry Points

Wave 1 says "check official sources directly". Searching a keyword is not checking: search-engine indexes lag Weibo posts by days or never carry them at all, and media do not cover marketing posts. **2026-12-31 case**: 《湮灭之潮》's official Weibo posted a 2027 New Year wallpaper at 17:09; no media relayed it; the daily run only queried `湮灭之潮 12月31日` (a date-locked query) and returned empty, so the 12-31 briefing reported "no new events" for that tracker. Opening the account timeline would have caught it in one fetch.

So each active tracker needs a **concrete URL**, opened directly in every update.

## How to open a Weibo timeline without login

| Route | Works from a headless fetch? | Note |
|---|---|---|
| `https://www.sina.cn/media/<uid>` | **Yes** | Sina mirror of the account timeline, post timestamps to the minute. **Preferred.** |
| `https://m.weibo.cn/u/<uid>` | No | Redirects to `visitor.passport.weibo.cn` login wall. |
| `https://weibo.com/<uid>` | No | Requires cookies; single-post links (`weibo.com/<uid>/<mid>`) may still render. |

`<uid>` is the numeric account id in `weibo.com/<uid>` or `m.weibo.cn/u/<uid>`.

## Registered channels

| Tracker | Official Weibo (uid) | Mirror URL to fetch | Official site / newsroom | Steam app | Notes |
|---|---|---|---|---|---|
| tracker_001 影之刃零 | 7834297049 《影之刃零》 | https://www.sina.cn/media/7834297049 | https://pbz.s-game.cn | — | |
| tracker_002 古剑 | 7647858130 《古剑》 | https://www.sina.cn/media/7647858130 | — | — | Studio account 上海烛龙 1338099162; game account is the primary one |
| tracker_003 国产新游戏发现 | — (industry tracker) | — | — | — | No single account; relies on Steam scan + vertical media across many games |
| tracker_004 不完全燃烧 | uid to verify | — | — | — | Account name 《不完全燃烧》; test letters also surfaced via 好游快爆 relays |
| tracker_005 猿公剑 | 7933924992 剑猫熊 (studio) | https://www.sina.cn/media/7933924992 | — | — | Developer account, no separate game account registered yet |
| tracker_006 无限大 | uid to verify | — | https://ananta.163.com/news/official/ | — | Site news feed stale since 2026-08; live updates are on Weibo/Bilibili |
| tracker_007 湮灭之潮 | 7965782974 《湮灭之潮》官方 | https://www.sina.cn/media/7965782974 | https://www.playtoa.com | 3292470 | |
| tracker_008 古神:风里希 | uid to verify | — | — | 4346690 | |
| tracker_009 雨之城 / Varsapura | uid to verify | — | — | — | Accounts renamed from Varsapura to 雨之城 around 2026-12-22 |

Add Bilibili / YouTube / X / TapTap / 小黑盒 URLs into the same row as they are verified. Keep uids, not display names: names change (Varsapura → 雨之城).

## Rules

1. **Every update opens the registered channels.** After the Steam scan, fetch each active tracker's mirror URL and read posts inside the window (last 48h for daily, 7 days for weekly). "Checked" means a fetch returned a page; a keyword query is not a check.
2. **Record it in the summary** — one line per tracker: `opened <channel> — latest post <date time>` (or "latest post older than window"). This is the written record the Wave-1 completion criterion asks for.
3. **Log in-window official-account posts even when media ignore them.** A formal notice / poster / date announcement on an official account is S-grade; a casual or greeting post is A-grade. Greetings, wallpapers, merch and event recaps are `importance: low`, `event_type: update` — still a record, never skipped. Release dates, prices, cancellations and equity still require a formal notice (`social-accounts.md`).
4. **Missing uid → fill it on the spot.** Find the account through the official site footer, a media screenshot, or `游戏名 + 官方微博`; verify the badge, then write the uid into this ledger before moving on. Never leave a tracker permanently unregistered.
5. **Non-Weibo channels count too.** A YouTube upload, Bilibili video or X post in the window is the same kind of first-party signal; if it is the only official channel, register it and fetch it.
