#!/usr/bin/env python3
"""Steam storefront direct scanner — wave-one source helper for china-game-tracker.

Hard boundaries:
- Calls only Steam's official public endpoints and writes candidate JSON for the
  agent to verify before ingestion through scripts/db.py.
- Never writes tracker.db and never calls code that mutates the database.
- Never scrapes SteamDB automatically (its FAQ forbids automated scraping; manual
  spot checks only).

Usage:
    python scripts/steam_scan.py --out data/steam_candidates.json
    python scripts/steam_scan.py --dry-run --max-pages 2 --delay 0.6
    python scripts/steam_scan.py --whitelist data/steam_whitelist.json

Optional whitelist format (exported by the agent from db.py entity list and
references/proper-nouns.md), default path is <data_dir>/steam_whitelist.json:
    {"studios": ["S-Game", "miHoYo", "Kuro Games"], "publishers": ["Bilibili Games"]}

Data directory can be overridden with CHINA_GAME_TRACKER_DATA_DIR.

Output structure:
    {
      "generated_at": "...",
      "window": "pages visible on the current day (not a full catalog)",
      "snapshot_stats": {...},
      "new_page": [...],
      "released": [...],
      "review_needed": [...],
      "errors": [...]
    }
"""

import argparse
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

STORE_BASE = "https://store.steampowered.com/"
DATA_DIR = Path(os.environ.get("CHINA_GAME_TRACKER_DATA_DIR", str(Path(__file__).resolve().parent.parent / "data"))).expanduser()
DEFAULT_SNAPSHOT = DATA_DIR / "steam_snapshot.json"
DEFAULT_OUT = DATA_DIR / "steam_candidates.json"
DEFAULT_WHITELIST = DATA_DIR / "steam_whitelist.json"

CJK_RE = re.compile(r"[\u3400-\u9fff]")
MAINLAND_CORP_RE = re.compile(
    r"(有限公司|股份有限公司|有限责任公司|工作室|(?:北京|上海|广州|深圳|成都|杭州|南京|武汉|重庆|厦门|苏州|西安|天津|长沙|福州|济南|青岛|合肥|宁波|无锡|珠海|东莞|佛山))"
)
APPID_RE = re.compile(r"/app/(\d+)/")
TITLE_RE = re.compile(r'<span class="title">([^<]+)</span>')
RELEASED_RE = re.compile(r'search_released">([^<]+)</div>')
TAG_RE = re.compile(r"<[^>]+>")

USER_AGENT = "Mozilla/5.0 (compatible; china-game-tracker/1.0; manual-research)"


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fetch_json(url, retries=3, delay=1.0, timeout=20):
    """带限速与指数退避的 JSON GET。"""
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            last_err = exc
            if attempt < retries - 1:
                time.sleep(delay * (2 ** attempt))
    raise RuntimeError(f"GET failed after {retries} attempts: {url} ({last_err})")


def seed_featured(delay):
    """种子 1：编辑精选位，new_releases 与 coming_soon。"""
    url = STORE_BASE + "api/featuredcategories/?cc=cn&l=schinese"
    data = fetch_json(url, delay=delay)
    appids = []
    for key in ("new_releases", "coming_soon", "top_sellers", "specials"):
        for item in (data.get(key) or {}).get("items", []):
            appid = item.get("id")
            if appid:
                appids.append((str(appid), f"featured:{key}"))
    return appids


def seed_search(sort_by="Released_DESC", extra_params=None, max_pages=4, delay=0.6):
    """种子 2/3：搜索结果分页（按发售日倒序、新品榜、即将推出）。"""
    params = {
        "query": "",
        "start": 0,
        "count": 50,
        "dynamic_data": "",
        "sort_by": sort_by,
        "category1": "998",
        "supportedlang": "schinese",
        "infinite": "1",
        "cc": "cn",
        "l": "schinese",
    }
    if extra_params:
        params.update(extra_params)
    appids = []
    seen = set()
    for page in range(max_pages):
        params["start"] = page * 50
        url = STORE_BASE + "search/results/?" + urllib.parse.urlencode(params)
        data = fetch_json(url, delay=delay)
        rows = APPID_RE.findall(data.get("results_html", ""))
        new_hits = [a for a in rows if a not in seen]
        if not new_hits:
            break
        seen.update(new_hits)
        for appid in new_hits:
            appids.append((appid, f"search:{params.get('filter', sort_by)}"))
        if len(rows) < 50:
            break
        time.sleep(delay)
    return appids


def collect_seeds(max_pages, delay):
    """多路种子取并集。"""
    seeds = {}
    batches = [
        ("featured", lambda: seed_featured(delay)),
        ("released_desc", lambda: seed_search("Released_DESC", max_pages=max_pages, delay=delay)),
        ("popularnew", lambda: seed_search("Released_DESC", {"filter": "popularnew"}, max_pages=max_pages, delay=delay)),
        ("coming_soon", lambda: seed_search("Released_DESC", {"filter": "coming_soon"}, max_pages=max_pages, delay=delay)),
    ]
    errors = []
    for label, fn in batches:
        try:
            for appid, origin in fn():
                seeds.setdefault(appid, set()).add(origin)
        except Exception as exc:  # noqa: BLE001 - 单路失败不阻断其余路
            errors.append(f"seed:{label}: {exc}")
    return seeds, errors


def fetch_details(appid, delay):
    """appdetails 单 appid 详情；绕过年龄门，无需 Cookie。"""
    url = STORE_BASE + f"api/appdetails?appids={appid}&l=schinese&cc=cn"
    payload = fetch_json(url, delay=delay)
    entry = payload.get(str(appid)) or {}
    if not entry.get("success"):
        return None
    return entry.get("data") or None


def clean_text(value):
    return html.unescape(TAG_RE.sub("", value or "")).strip()


def parse_detail(appid, data, now):
    """从 appdetails 提取标准化字段。"""
    rel = data.get("release_date") or {}
    price = data.get("price_overview") or {}
    return {
        "appid": appid,
        "name": data.get("name", ""),
        "type": data.get("type", ""),
        "developers": data.get("developers") or [],
        "publishers": data.get("publishers") or [],
        "supported_languages": clean_text(data.get("supported_languages", "")),
        "release_date": rel.get("date", ""),
        "coming_soon": bool(rel.get("coming_soon", False)),
        "price_cny": price.get("final_formatted", ""),
        "website": (data.get("website") or "").strip(),
        "is_free": bool(data.get("is_free", False)),
        "first_seen_at": now,
        "last_checked_at": now,
    }


def load_whitelist(path):
    if not path or not Path(path).exists():
        return {"studios": [], "publishers": []}
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return {
            "studios": [str(x).lower() for x in raw.get("studios", [])],
            "publishers": [str(x).lower() for x in raw.get("publishers", [])],
        }
    except (OSError, json.JSONDecodeError):
        return {"studios": [], "publishers": []}


def classify_origin(detail, whitelist):
    """国产预筛：强信号直接进候选，弱信号进待核区。

    支持简体中文不等于国产；仅凭简中 + CNY + 中文名不进正文。
    """
    devs = detail.get("developers") or []
    pubs = detail.get("publishers") or []
    names = devs + pubs
    joined = " ".join(names).lower()
    name = detail.get("name", "")
    languages = detail.get("supported_languages", "")

    strong = []
    for label, value in [("developer", devs), ("publisher", pubs)]:
        for entity in value:
            low = entity.lower()
            if low in whitelist["studios"] or low in whitelist["publishers"]:
                strong.append(f"whitelist:{label}:{entity}")
            if CJK_RE.search(entity):
                strong.append(f"cjk_{label}:{entity}")
    if MAINLAND_CORP_RE.search(joined):
        strong.append("mainland_corporate_entity_in_names")
    if MAINLAND_CORP_RE.search(detail.get("website", "")):
        strong.append("mainland_corporate_entity_in_website")

    weak = []
    if "简体中文" in languages or "Simplified Chinese" in languages:
        weak.append("schinese_supported")
    if detail.get("price_cny"):
        weak.append("cny_pricing")
    if CJK_RE.search(name):
        weak.append("cjk_title")

    if strong:
        return "strong", sorted(set(strong))
    return "review_needed", sorted(set(weak))


def build_candidate(detail, event_kind, origins, signals, confidence):
    return {
        "appid": detail["appid"],
        "name": detail["name"],
        "type": detail["type"],
        "developers": detail["developers"],
        "publishers": detail["publishers"],
        "release_date": detail["release_date"],
        "coming_soon": detail["coming_soon"],
        "price_cny": detail["price_cny"],
        "website": detail["website"],
        "first_seen_at": detail["first_seen_at"],
        "seeds": sorted(origins),
        "signals": signals,
        "confidence": confidence,
        "suggested_event_type": "game_announcement" if event_kind == "new_page" else "game_release",
        "suggested_source": {
            "source_name": f"Steam Store: {detail['name']}",
            "source_url": f"https://store.steampowered.com/app/{detail['appid']}/",
            "source_type": "official",
            "source_level": "S",
            "platform": "steam",
            "region": "cn",
            "independence_group": f"steam_app_{detail['appid']}",
        },
        "event_date_basis": (
            "first_seen_at（当日可见的新页面，非商店页创建日）"
            if event_kind == "new_page"
            else "release_date（coming_soon 由 true 翻 false）"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="Steam storefront direct scanner (candidates only, never writes tracker.db)")
    parser.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT, help="local snapshot path")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="candidate list output path")
    parser.add_argument("--whitelist", type=Path, default=DEFAULT_WHITELIST,
                        help="Chinese studio/publisher whitelist JSON (defaults to steam_whitelist.json in the data directory; skipped if absent)")
    parser.add_argument("--max-pages", type=int, default=4, help="max pages per search route, 50 results per page")
    parser.add_argument("--delay", type=float, default=1.0, help="request delay in seconds; appdetails soft limit is about 200 calls per 5 minutes, keep >= 0.8")
    parser.add_argument("--batch-size", type=int, default=20, help="snapshot flush interval in processed appdetails (resume support)")
    parser.add_argument("--dry-run", action="store_true", help="print statistics without writing snapshot or candidate files")
    args = parser.parse_args()

    now = utc_now()
    snapshot = {}
    if args.snapshot.exists():
        try:
            snapshot = json.loads(args.snapshot.read_text(encoding="utf-8")).get("apps", {})
        except (OSError, json.JSONDecodeError):
            snapshot = {}

    seeds, errors = collect_seeds(args.max_pages, args.delay)
    whitelist = load_whitelist(args.whitelist)
    candidates = {"new_page": [], "released": [], "review_needed": []}
    checked = 0

    for appid, origins in sorted(seeds.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
        try:
            data = fetch_details(appid, delay=args.delay)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"appdetails:{appid}: {exc}")
            continue
        checked += 1
        if not data or data.get("type") != "game":
            continue

        detail = parse_detail(appid, data, now)
        prev = snapshot.get(appid)
        if prev:
            detail["first_seen_at"] = prev.get("first_seen_at") or now
        confidence, signals = classify_origin(detail, whitelist)

        if prev is None:
            kind = "new_page" if confidence == "strong" else "review_needed"
            candidates[kind].append(build_candidate(detail, "new_page", origins, signals, confidence))
        elif prev.get("coming_soon") and not detail["coming_soon"]:
            kind = "released" if confidence == "strong" else "review_needed"
            candidates[kind].append(build_candidate(detail, "released", origins, signals, confidence))

        snapshot[appid] = detail
        if checked % 25 == 0:
            print(f"[steam_scan] {checked}/{len(seeds)} appdetails checked", file=sys.stderr, flush=True)
        if not args.dry_run and checked % args.batch_size == 0:
            args.snapshot.parent.mkdir(parents=True, exist_ok=True)
            args.snapshot.write_text(
                json.dumps({"updated_at": now, "apps": snapshot}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

    result = {
        "generated_at": now,
        "window": "当日可见的新页面（多路种子并集，非 Steam 全量）",
        "snapshot_stats": {"seed_appids": len(seeds), "details_checked": checked, "snapshot_size": len(snapshot)},
        "new_page": candidates["new_page"],
        "released": candidates["released"],
        "review_needed": candidates["review_needed"],
        "errors": errors,
    }

    if not args.dry_run:
        args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.snapshot.write_text(
            json.dumps({"updated_at": now, "apps": snapshot}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "generated_at": now,
        "dry_run": args.dry_run,
        "stats": result["snapshot_stats"],
        "new_page": len(result["new_page"]),
        "released": len(result["released"]),
        "review_needed": len(result["review_needed"]),
        "errors": len(errors),
        "out": None if args.dry_run else str(args.out),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
