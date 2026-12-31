#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""China Game Tracker — SQLite data layer.

Implements Layer 2 (Data Persistence) of the three-layer architecture.
All commands print a single JSON object to stdout so a Skill or scheduler
can parse them. Internal timestamps are ISO 8601 in UTC.

Data directory
--------------
  Defaults to <skill_dir>/data. Set CHINA_GAME_TRACKER_DATA_DIR to share one
  database and Steam snapshot across multiple AI clients (WorkBuddy, Claude Code,
  Codex, etc.). --db overrides the database path per call.

Usage examples
--------------
  python db.py init
  python db.py tracker   add        --json '{"name":"Game Science","mode":"studio","description":"...","scope":{...},"monitoring":{"frequency":"weekly","priority":"normal"}}'
  python db.py tracker   get        --id tracker_001
  python db.py tracker   list       --where '{"mode":"studio"}' --limit 50
  python db.py tracker   update     --id tracker_001 --json '{"monitoring":{"frequency":"daily","priority":"high"}}' --reason "User raised frequency"
  python db.py tracker   set-status --id tracker_001 --status paused
  python db.py tracker   link-entity --id tracker_001 --entity entity_001
  python db.py tracker   link-event  --id tracker_001 --event  event_001
  python db.py entity    add        --json '{"entity_type":"studio","canonical_name":"Game Science","aliases":["游戏科学"]}'
  python db.py entity    find       --name '游戏科学'
  python db.py event     add        --json '{"event_type":"game_announcement","title":"...","related_entities":["entity_001"],"event_date":"2026-12-01T00:00:00+00:00","sources":["source_001"],"verification_status":"confirmed","importance":"high"}'
  python db.py event     update     --id event_001 --json '{"analysis":"...","verification_status":"corroborated"}' --reason "Updated status after cross-check"
  python db.py source    add        --json '{"source_name":"...","source_url":"https://...","source_type":"official","source_level":"S","independence_group":"grp_001"}'
  python db.py source    update     --id source_001 --json '{"source_url":"https://..."}' --reason "Fixed broken URL"
  python db.py source    check-independence --ids source_001,source_002
  python db.py rel       add        --from entity_001 --to entity_002 --relation develops --evidence source_001
  python db.py revision  list       --table events --id event_001
  python db.py dedup-key             --json '{"related_entities":["entity_001"],"event_type":"new","event_date":"2026-12-01","title":"New game announced"}'
  python db.py stats
  python db.py export                --out data/backup.json

Guarantees (spec section 9.5)
-----------------------------
* Unique IDs for trackers, entities, events, sources.
* One event may link to multiple trackers (tracker_events join table).
* Raw sources are never overwritten by analysis results.
* Historical events are never hard-deleted (no event delete command).
* Every update writes a full snapshot into revisions.
* All timestamps UTC ISO 8601.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("CHINA_GAME_TRACKER_DATA_DIR", str(SKILL_DIR / "data"))).expanduser()
DEFAULT_DB = str(DATA_DIR / "tracker.db")

# table -> {column: sqlite type}. Single source of truth for schema.
TABLES: dict[str, dict[str, str]] = {
    "counters": {
        "name": "TEXT PRIMARY KEY",
        "value": "INTEGER NOT NULL",
    },
    "trackers": {
        "tracker_id": "TEXT PRIMARY KEY",
        "name": "TEXT NOT NULL",
        "mode": "TEXT NOT NULL",
        "description": "TEXT",
        "status": "TEXT NOT NULL",
        "scope": "TEXT",
        "monitoring": "TEXT",
        "created_at": "TEXT",
        "updated_at": "TEXT",
        "last_checked_at": "TEXT",
    },
    "entities": {
        "entity_id": "TEXT PRIMARY KEY",
        "entity_type": "TEXT NOT NULL",
        "canonical_name": "TEXT NOT NULL",
        "aliases": "TEXT",
        "description": "TEXT",
        "official_website": "TEXT",
        "location": "TEXT",
        "related_entities": "TEXT",
        "sources": "TEXT",
        "verification_status": "TEXT",
        "first_seen_at": "TEXT",
        "last_updated_at": "TEXT",
    },
    "events": {
        "event_id": "TEXT PRIMARY KEY",
        "event_type": "TEXT NOT NULL",
        "title": "TEXT NOT NULL",
        "description": "TEXT",
        "related_entities": "TEXT",
        "event_date": "TEXT",
        "published_at": "TEXT",
        "discovered_at": "TEXT",
        "sources": "TEXT",
        "verification_status": "TEXT",
        "importance": "TEXT",
        "dedup_key": "TEXT UNIQUE",
        "historical_comparison": "TEXT",
        "analysis": "TEXT",
        "report_policy": "TEXT",
        "origin_event_id": "TEXT",
        "reported_at": "TEXT",
    },
    "sources": {
        "source_id": "TEXT PRIMARY KEY",
        "source_name": "TEXT NOT NULL",
        "source_url": "TEXT",
        "source_type": "TEXT",
        "source_level": "TEXT",
        "publication_date": "TEXT",
        "retrieved_at": "TEXT",
        "supports_events": "TEXT",
        "independence_group": "TEXT",
        "platform": "TEXT",
        "region": "TEXT",
        "account_handle": "TEXT",
    },
    "relationships": {
        "rel_id": "INTEGER PRIMARY KEY AUTOINCREMENT",
        "from_entity": "TEXT NOT NULL",
        "to_entity": "TEXT NOT NULL",
        "relation": "TEXT NOT NULL",
        "evidence_source": "TEXT",
        "candidate": "INTEGER DEFAULT 1",
        "created_at": "TEXT",
    },
    "revisions": {
        "rev_id": "INTEGER PRIMARY KEY AUTOINCREMENT",
        "table_name": "TEXT NOT NULL",
        "record_id": "TEXT NOT NULL",
        "snapshot": "TEXT NOT NULL",
        "reason": "TEXT",
        "revised_at": "TEXT",
    },
    "tracker_events": {
        "tracker_id": "TEXT NOT NULL",
        "event_id": "TEXT NOT NULL",
        "linked_at": "TEXT",
    },
    "tracker_entities": {
        "tracker_id": "TEXT NOT NULL",
        "entity_id": "TEXT NOT NULL",
        "linked_at": "TEXT",
    },
}

ID_FIELDS: dict[str, tuple[str, str]] = {
    "trackers": ("tracker_id", "tracker"),
    "entities": ("entity_id", "entity"),
    "events": ("event_id", "event"),
    "sources": ("source_id", "source"),
}

CREATE_TS = {"trackers", "entities", "events", "sources"}
UPDATE_TS = {"trackers": "updated_at", "entities": "last_updated_at"}

PRIMARY_KEY_OF = {
    "trackers": "tracker_id",
    "entities": "entity_id",
    "events": "event_id",
    "sources": "source_id",
}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def connect(db_path: str) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    for table, defn in TABLES.items():
        cols = ", ".join(f'"{k}" {v}' for k, v in defn.items())
        conn.execute(f'CREATE TABLE IF NOT EXISTS "{table}" ({cols})')
        # Migrate older databases: add any column defined in TABLES but missing
        # from the existing table. Primary-key columns are never added late.
        existing = {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
        for col, coldef in defn.items():
            if col in existing:
                continue
            if "PRIMARY KEY" in coldef.upper() or "UNIQUE" in coldef.upper():
                continue
            conn.execute(f'ALTER TABLE "{table}" ADD COLUMN "{col}" {coldef}')
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_event_dedup ON events(dedup_key)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_entity_name ON entities(canonical_name)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_source_group ON sources(independence_group)"
    )
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_tracker_entity ON tracker_events(tracker_id, event_id)"
    )
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_tracker_ent ON tracker_entities(tracker_id, entity_id)"
    )
    conn.commit()


def next_id(conn: sqlite3.Connection, table: str) -> str:
    """Monotonic ID via counters table. Prefix derived from table name."""
    prefix = {
        "trackers": "tracker",
        "entities": "entity",
        "events": "event",
        "sources": "source",
    }[table]
    key = f"{table}:{prefix}"
    conn.execute("INSERT OR IGNORE INTO counters (name, value) VALUES (?, 0)", (key,))
    conn.execute("UPDATE counters SET value = value + 1 WHERE name = ?", (key,))
    value = conn.execute(
        "SELECT value FROM counters WHERE name = ?", (key,)
    ).fetchone()[0]
    # Counter self-healing: if the counter lags behind existing IDs (e.g. after
    # a migration or forced insert), jump past the highest suffix in the table.
    rows = conn.execute(f"SELECT {prefix}_id FROM {table}").fetchall()
    suffixes = [
        int(r[0].rsplit("_", 1)[-1])
        for r in rows
        if r[0] and r[0].rsplit("_", 1)[-1].isdigit()
    ]
    if suffixes and value <= max(suffixes):
        value = max(suffixes) + 1
        conn.execute("UPDATE counters SET value = ? WHERE name = ?", (value, key))
    return f"{prefix}_{int(value):03d}"


def row_to_dict(table: str, row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = {k: row[k] for k in row.keys()}
    for col in JSON_COLS.get(table, set()):
        if isinstance(data.get(col), str):
            try:
                data[col] = json.loads(data[col])
            except (ValueError, TypeError):
                pass
    return data


JSON_COLS: dict[str, set[str]] = {
    "trackers": {"scope", "monitoring"},
    "entities": {"aliases", "related_entities", "sources"},
    "events": {"related_entities", "sources"},
    "sources": {"supports_events"},
}


def get_row(conn: sqlite3.Connection, table: str, rid: str) -> dict[str, Any] | None:
    id_field = {"trackers": "tracker_id", "entities": "entity_id", "events": "event_id", "sources": "source_id"}[table]
    cur = conn.execute(f'SELECT * FROM "{table}" WHERE "{id_field}" = ?', (rid,))
    return row_to_dict(table, cur.fetchone())


def list_rows(conn: sqlite3.Connection, table: str, where: dict[str, Any] | None, limit: int) -> list[dict[str, Any]]:
    sql = f'SELECT * FROM "{table}"'
    params: list[Any] = []
    if where:
        clauses = []
        for key, value in where.items():
            if key not in TABLES[table]:
                continue
            if isinstance(value, (list, dict)):
                value = json.dumps(value, ensure_ascii=False)
            clauses.append(f'"{key}" = ?')
            params.append(value)
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
    sql += f" LIMIT {int(limit)}"
    rows = conn.execute(sql, params).fetchall()
    return [row_to_dict(table, r) for r in rows]  # type: ignore[arg-type]


def insert_row(conn: sqlite3.Connection, table: str, payload: dict[str, Any]) -> dict[str, Any]:
    defn = TABLES[table]
    id_field = {"trackers": "tracker_id", "entities": "entity_id", "events": "event_id", "sources": "source_id"}[table]
    row: dict[str, Any] = {}
    if not payload.get(id_field):
        row[id_field] = next_id(conn, table)
    for col in defn:
        if col in row:
            continue
        if col in payload:
            value = payload[col]
            if col in JSON_COLS.get(table, set()) and not isinstance(value, str):
                value = json.dumps(value, ensure_ascii=False)
            row[col] = value
        elif col in ("created_at", "first_seen_at", "retrieved_at", "discovered_at"):
            row[col] = now_utc()
        elif col in ("updated_at", "last_updated_at"):
            row[col] = now_utc()
        else:
            row[col] = None
    cols = ", ".join(f'"{k}"' for k in row)
    placeholders = ", ".join("?" for _ in row)
    conn.execute(f'INSERT INTO "{table}" ({cols}) VALUES ({placeholders})', tuple(row.values()))
    conn.commit()
    return get_row(conn, table, row[id_field])  # type: ignore[return-value]


def update_row(conn: sqlite3.Connection, table: str, rid: str, payload: dict[str, Any], reason: str) -> dict[str, Any] | None:
    old = get_row(conn, table, rid)
    if old is None:
        return None
    conn.execute(
        "INSERT INTO revisions (table_name, record_id, snapshot, reason, revised_at) VALUES (?,?,?,?,?)",
        (table, rid, json.dumps(old, ensure_ascii=False), reason or "update", now_utc()),
    )
    id_field = {"trackers": "tracker_id", "entities": "entity_id", "events": "event_id", "sources": "source_id"}[table]
    ts_col = "updated_at" if "updated_at" in TABLES[table] else "last_updated_at"
    allowed = [k for k in TABLES[table] if k != id_field and k in payload]
    if ts_col in TABLES[table] and ts_col not in allowed:
        allowed.append(ts_col)
    sets: list[str] = []
    values: list[Any] = []
    for col in allowed:
        if col == ts_col:
            values.append(now_utc())
        elif col in JSON_COLS.get(table, set()) and not isinstance(payload[col], str):
            values.append(json.dumps(payload[col], ensure_ascii=False))
        else:
            values.append(payload[col])
        sets.append(f'"{col}" = ?')
    if sets:
        conn.execute(f'UPDATE "{table}" SET {", ".join(sets)} WHERE "{id_field}" = ?', values + [rid])
    conn.commit()
    return get_row(conn, table, rid)


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def compute_dedup_key(related_entities: list[str] | None, event_type: str | None, event_date: str | None, title: str | None) -> str:
    """Fingerprint = sorted entities + event type + event date(day) + normalized title.

    Heuristic only; final duplicate judgement remains with the AI. media reprints
    of one event share entities/type/date/title and therefore collapse to one key.
    """
    ents = "|".join(sorted(str(x) for x in (related_entities or [])))
    day = (event_date or "")[:10]
    norm_title = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", str(title or "").lower())
    raw = f"{ents}::{event_type or ''}::{day}::{norm_title}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def read_payload(args: argparse.Namespace) -> dict[str, Any]:
    if getattr(args, "file", None):
        return json.loads(Path(args.file).read_text(encoding="utf-8"))
    if getattr(args, "json", None):
        return json.loads(args.json)
    return {}


def emit(**kwargs: Any) -> None:
    print(json.dumps(kwargs, ensure_ascii=False, indent=2))


def fail(message: str) -> None:
    emit(ok=False, error=message)
    sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="China Game Tracker SQLite data layer")
    p.add_argument("--db", default=DEFAULT_DB, help="Path to SQLite database")
    p.add_argument("entity", choices=[
        "init", "tracker", "entity", "event", "source", "rel", "revision",
        "dedup-key", "stats", "export", "report-data",
    ])
    p.add_argument("action", nargs="?")
    p.add_argument("--id")
    p.add_argument("--json")
    p.add_argument("--file")
    p.add_argument("--where")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--name")
    p.add_argument("--status")
    p.add_argument("--entity", dest="link_entity")
    p.add_argument("--event")
    p.add_argument("--table")
    p.add_argument("--from", dest="from_entity")
    p.add_argument("--to", dest="to_entity")
    p.add_argument("--relation")
    p.add_argument("--evidence")
    p.add_argument("--ids")
    p.add_argument("--all-in-window", dest="all_in_window",
                   help="event mark-reported: tracker id whose in-window body events are all marked")
    p.add_argument("--reason")
    p.add_argument("--out")
    p.add_argument("--force", action="store_true")
    p.add_argument("--dedup-key")
    p.add_argument("--window", default="24h",
                   help="report-data time window: 24h (default), 48h, 7d, or all")
    p.add_argument("--basis", default="event_date",
                   choices=["event_date", "published_at", "discovered_at"],
                   help="report-data window basis: event_date (default, when it happened), "
                        "published_at (source publish time), or discovered_at (when logged)")
    p.add_argument("--include-reported", action="store_true", dest="include_reported",
                   help="report-data: keep already-reported events in the body. Weekly roundups "
                        "cover the whole week with no watermark dedup; daily reports keep dedup.")
    return p


def main() -> None:
    args = build_parser().parse_args()
    conn = connect(args.db)

    if args.entity == "init":
        init_db(conn)
        emit(ok=True, db=args.db, message="Database initialized", tables=list(TABLES.keys()))
        return

    init_db(conn)  # idempotent, so individual commands work on a fresh DB

    if args.entity == "tracker":
        action = args.action
        if action == "add":
            payload = read_payload(args)
            for required in ("name", "mode"):
                if not payload.get(required):
                    fail(f"tracker add requires '{required}'")
            payload.setdefault("status", "active")
            row = insert_row(conn, "trackers", payload)
            emit(ok=True, tracker=row)
        elif action == "get":
            row = get_row(conn, "trackers", args.id or "")
            emit(ok=row is not None, tracker=row)
        elif action == "list":
            where = json.loads(args.where) if args.where else None
            emit(ok=True, trackers=list_rows(conn, "trackers", where, args.limit))
        elif action == "update":
            row = update_row(conn, "trackers", args.id or "", read_payload(args), args.reason or "")
            emit(ok=row is not None, tracker=row)
        elif action == "set-status":
            if args.status not in ("active", "paused", "archived", "deleted"):
                fail("status must be active|paused|archived|deleted")
            row = update_row(conn, "trackers", args.id or "", {"status": args.status}, args.reason or "set-status")
            emit(ok=row is not None, tracker=row)
        elif action == "link-entity":
            if not args.id or not args.link_entity:
                fail("link-entity requires --id <tracker> and --entity <entity>")
            trow = conn.execute(
                "SELECT * FROM trackers WHERE tracker_id = ?", (args.id,)
            ).fetchone()
            if not trow:
                fail(f"tracker not found: {args.id}")
            erow = conn.execute(
                "SELECT * FROM entities WHERE entity_id = ?", (args.link_entity,)
            ).fetchone()
            if not erow:
                fail(f"entity not found: {args.link_entity}")
            conn.execute(
                "INSERT OR IGNORE INTO tracker_entities (tracker_id, entity_id, linked_at) VALUES (?,?,?)",
                (args.id, args.link_entity, now_utc()),
            )
            # Keep trackers.scope.entities in sync with the join table, so the
            # declared scope never drifts from what is actually linked.
            trk = row_to_dict("trackers", trow)
            scope = trk.get("scope") or {}
            if isinstance(scope, str):
                try:
                    scope = json.loads(scope)
                except (json.JSONDecodeError, TypeError):
                    scope = {}
            if not isinstance(scope, dict):
                scope = {}
            ents = list(scope.get("entities") or [])
            added = args.link_entity not in ents
            if added:
                ents.append(args.link_entity)
                scope["entities"] = ents
                conn.execute(
                    "UPDATE trackers SET scope = ?, updated_at = ? WHERE tracker_id = ?",
                    (json.dumps(scope, ensure_ascii=False), now_utc(), args.id),
                )
            conn.commit()
            emit(ok=True, tracker_id=args.id, entity_id=args.link_entity,
                 scope_updated=added, scope_entities=ents)
        elif action == "link-event":
            if not args.id or not args.event:
                fail("link-event requires --id <tracker> and --event <event>")
            if not conn.execute(
                "SELECT 1 FROM trackers WHERE tracker_id = ?", (args.id,)
            ).fetchone():
                fail(f"tracker not found: {args.id}")
            if not conn.execute(
                "SELECT 1 FROM events WHERE event_id = ?", (args.event,)
            ).fetchone():
                fail(f"event not found: {args.event}")
            conn.execute(
                "INSERT OR IGNORE INTO tracker_events (tracker_id, event_id, linked_at) VALUES (?,?,?)",
                (args.id, args.event, now_utc()),
            )
            conn.commit()
            emit(ok=True, tracker_id=args.id, event_id=args.event)
        elif action == "unlink-event":
            if not args.id or not args.event:
                fail("unlink-event requires --id <tracker> and --event <event>")
            cur = conn.execute(
                "DELETE FROM tracker_events WHERE tracker_id = ? AND event_id = ?",
                (args.id, args.event),
            )
            conn.commit()
            emit(ok=True, tracker_id=args.id, event_id=args.event,
                 removed=cur.rowcount,
                 message="Event unlinked from tracker; the event itself is unchanged")
        else:
            fail("tracker action must be add|get|list|update|set-status|link-entity|link-event|unlink-event")

    elif args.entity == "entity":
        action = args.action
        if action == "add":
            payload = read_payload(args)
            if not payload.get("canonical_name") or not payload.get("entity_type"):
                fail("entity add requires 'canonical_name' and 'entity_type'")
            row = insert_row(conn, "entities", payload)
            emit(ok=True, entity=row)
        elif action == "get":
            row = get_row(conn, "entities", args.id or "")
            emit(ok=row is not None, entity=row)
        elif action == "list":
            where = json.loads(args.where) if args.where else None
            emit(ok=True, entities=list_rows(conn, "entities", where, args.limit))
        elif action == "update":
            row = update_row(conn, "entities", args.id or "", read_payload(args), args.reason or "")
            emit(ok=row is not None, entity=row)
        elif action == "find":
            name = args.name or ""
            rows = list_rows(conn, "entities", None, max(args.limit, 1000))
            exact, alias, fuzzy = [], [], []
            for e in rows:
                canon = e.get("canonical_name") or ""
                aliases = e.get("aliases") or []
                if name.lower() == canon.lower():
                    exact.append(e)
                elif any(name.lower() == str(a).lower() for a in aliases):
                    alias.append(e)
                elif name and (name.lower() in canon.lower() or any(name.lower() in str(a).lower() for a in aliases)):
                    fuzzy.append(e)
            emit(ok=True, query=name, exact=exact, alias=alias, fuzzy=fuzzy)
        else:
            fail("entity action must be add|get|list|update|find")

    elif args.entity == "event":
        action = args.action
        if action == "add":
            payload = read_payload(args)
            for required in ("event_type", "title"):
                if not payload.get(required):
                    fail(f"event add requires '{required}'")
            payload.setdefault("discovered_at", now_utc())
            key = args.dedup_key or compute_dedup_key(
                payload.get("related_entities"),
                payload.get("event_type"),
                payload.get("event_date"),
                payload.get("title"),
            )
            if args.force:
                key = f"{key}-{secrets.token_hex(2)}"
            payload["dedup_key"] = key
            dup = conn.execute("SELECT event_id FROM events WHERE dedup_key = ?", (key,)).fetchone()
            if dup:
                emit(ok=False, status="duplicate", event_id=dup[0], dedup_key=key,
                     message="Same event already recorded; do not create a second event. Link it to the tracker instead.")
            else:
                row = insert_row(conn, "events", payload)
                emit(ok=True, status="created", event=row)
        elif action == "get":
            row = get_row(conn, "events", args.id or "")
            emit(ok=row is not None, event=row)
        elif action == "list":
            where = json.loads(args.where) if args.where else None
            emit(ok=True, events=list_rows(conn, "events", where, args.limit))
        elif action == "update":
            row = update_row(conn, "events", args.id or "", read_payload(args), args.reason or "")
            emit(ok=row is not None, event=row)
        elif action == "mark-reported":
            # Set the report watermark. Must NOT go through update_row: that
            # writes a revision, which would make changed_since_report true on
            # the next report and re-print an event we just marked as reported.
            stamp = now_utc()
            targets: list[str] = []
            if args.id:
                targets.append(args.id)
            if args.ids:
                targets += [x.strip() for x in args.ids.split(",") if x.strip()]
            if args.all_in_window:
                # Mark every current in-window body event of this tracker.
                # Body = events list from the same filtering report-data uses
                # (dedup_key not needed; use reported_at + window date).
                wm = {"24h": 1, "48h": 2, "7d": 7}
                days = wm.get(args.window, 1)
                wdate = (datetime.now(timezone.utc) - timedelta(days=days)).date().isoformat()
                tdate = datetime.now(timezone.utc).date().isoformat()
                linked = [r[0] for r in conn.execute(
                    "SELECT event_id FROM tracker_events WHERE tracker_id = ?",
                    (args.all_in_window,)
                ).fetchall()]
                if linked:
                    ph = ",".join("?" for _ in linked)
                    rows = conn.execute(
                        f'SELECT event_id FROM events WHERE event_id IN ({ph}) '
                        "AND COALESCE(report_policy,'normal') != 'baseline' "
                        "AND COALESCE(substr(event_date,1,10), '') >= ? "
                        "AND COALESCE(substr(event_date,1,10), '') <= ?",
                        linked + [wdate, tdate],
                    ).fetchall()
                    targets += [r[0] for r in rows]
            targets = list(dict.fromkeys(targets))
            marked: list[str] = []
            for eid in targets:
                cur = conn.execute(
                    "UPDATE events SET reported_at = ? WHERE event_id = ? AND reported_at IS NULL",
                    (stamp, eid),
                )
                if cur.rowcount:
                    marked.append(eid)
            conn.commit()
            emit(ok=True, marked_count=len(marked), marked=marked, marked_at=stamp,
                 requested=len(targets),
                 message="Report watermark set; marked events will stay out of the body unless updated later")
        elif action == "audit-dates":
            # Flag event_date problems so "when did it actually happen" is checked,
            # not assumed. Most reliable signal: a source published before the event.
            today = datetime.now(timezone.utc).date().isoformat()
            payload = read_payload(args)
            include_future = bool(payload.get("include_future"))
            issues = []
            for row in conn.execute("SELECT * FROM events").fetchall():
                ev = row_to_dict("events", row)
                ed = (ev.get("event_date") or "")[:10]
                pa = (ev.get("published_at") or "")[:10]
                da = (ev.get("discovered_at") or "")[:10]
                flags = []
                if not ed:
                    flags.append("missing event_date")
                elif ed > today:
                    if include_future:
                        flags.append(f"scheduled/future ({ed})")
                elif pa and pa < ed:
                    flags.append(f"published_at {pa} earlier than event_date {ed} - event likely happened {pa}")
                if ed and da and ed == da and not pa:
                    flags.append("event_date equals discovered_at with no published_at - verify actual date")
                # Vague time words in the description while dated today/tomorrow
                # usually mean the real date was never traced.
                desc = (ev.get("description") or "") + (ev.get("title") or "")
                # "日前" must not match a concrete deadline like "12月23日前"
                # (digit/日 preceding 日前) - only flag the bare vague use.
                vague = [w for w in ("上周", "近日", "不久前", "本周早些时候") if w in desc]
                if re.search(r"(?<![0-9一二三四五六七八九十〇零百千月日号周])日前", desc):
                    vague.append("日前")
                if vague and ed and ed >= today:
                    flags.append(f"description says {'/'.join(vague)} but event_date is {ed} - trace the real date")
                if flags:
                    issues.append({
                        "event_id": ev.get("event_id"),
                        "title": (ev.get("title") or "")[:60],
                        "event_date": ed,
                        "published_at": pa,
                        "discovered_at": da,
                        "flags": flags,
                    })
            issues.sort(key=lambda x: (x["event_date"] or "", x["event_id"]))
            emit(ok=True, audited=conn.execute("SELECT COUNT(*) FROM events").fetchone()[0],
                 issues_count=len(issues), issues=issues)
        else:
            fail("event action must be add|get|list|update|mark-reported|audit-dates")

    elif args.entity == "source":
        action = args.action
        if action == "add":
            payload = read_payload(args)
            for required in ("source_name", "source_url"):
                if not payload.get(required):
                    fail(f"source add requires '{required}'")
            payload.setdefault("retrieved_at", now_utc())
            row = insert_row(conn, "sources", payload)
            emit(ok=True, source=row)
        elif action == "get":
            row = get_row(conn, "sources", args.id or "")
            emit(ok=row is not None, source=row)
        elif action == "list":
            where = json.loads(args.where) if args.where else None
            emit(ok=True, sources=list_rows(conn, "sources", where, args.limit))
        elif action == "update":
            row = update_row(conn, "sources", args.id or "", read_payload(args), args.reason or "")
            emit(ok=row is not None, source=row)
        elif action == "check-independence":
            ids = [s.strip() for s in (args.ids or "").split(",") if s.strip()]
            sources = [get_row(conn, "sources", sid) for sid in ids]
            sources = [s for s in sources if s]
            groups = {s.get("independence_group") or s["source_id"] for s in sources}
            emit(ok=True, requested=len(ids), found=len(sources),
                 independent_sources=len(groups), groups=sorted(groups),
                 message="Corroboration requires sources from different independence_group values. Reprints sharing a group do not count as independent.")
        else:
            fail("source action must be add|get|list|update|check-independence")

    elif args.entity == "rel":
        action = args.action
        if action == "add":
            if not all([args.from_entity, args.to_entity, args.relation]):
                fail("rel add requires --from, --to and --relation")
            cur = conn.execute(
                "INSERT INTO relationships (from_entity, to_entity, relation, evidence_source, candidate, created_at) VALUES (?,?,?,?,?,?)",
                (args.from_entity, args.to_entity, args.relation, args.evidence,
                 0 if args.evidence else 1, now_utc()),
            )
            conn.commit()
            emit(ok=True, rel_id=cur.lastrowid, from_entity=args.from_entity, to_entity=args.to_entity,
                 relation=args.relation, candidate=not bool(args.evidence))
        elif action == "list":
            key = args.link_entity or args.id
            rows = conn.execute(
                "SELECT * FROM relationships WHERE from_entity = ? OR to_entity = ? ORDER BY rel_id",
                (key, key),
            ).fetchall()
            emit(ok=True, relationships=[dict(r) for r in rows])
        else:
            fail("rel action must be add|list")

    elif args.entity == "revision":
        if args.action == "list":
            rows = conn.execute(
                "SELECT * FROM revisions WHERE table_name = ? AND record_id = ? ORDER BY rev_id",
                (args.table or "", args.id or ""),
            ).fetchall()
            items = []
            for r in rows:
                item = dict(r)
                try:
                    item["snapshot"] = json.loads(item["snapshot"])
                except (ValueError, TypeError):
                    pass
                items.append(item)
            emit(ok=True, revisions=items)
        else:
            fail("revision action must be list")

    elif args.entity == "dedup-key":
        payload = read_payload(args)
        key = compute_dedup_key(
            payload.get("related_entities"), payload.get("event_type"),
            payload.get("event_date"), payload.get("title"),
        )
        emit(ok=True, dedup_key=key)

    elif args.entity == "stats":
        counts = {}
        for table in TABLES:
            if table == "counters":
                continue
            counts[table] = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        emit(ok=True, db=args.db, counts=counts)

    elif args.entity == "report-data":
        # Report-ready payload: events of a tracker, sorted by event_date DESC,
        # with each source expanded to {id, name, url, level, group}.
        # This is the single source of truth for clickable links in reports.
        #
        # --window filters by EVENT DATE (when the thing happened), not by
        # discovered_at. Filtering by discovery time made late-ingested old news
        # look like "the past 24 hours": a launch from October or a review roundup
        # from November would show up as today's development just because it was
        # logged today. Events dated inside the window are the main list; events
        # discovered inside the window but dated earlier are returned separately
        # in "backfill" so a report can show them as late additions, never as
        # current news.
        # --basis discovered_at restores the old behaviour for audits.
        window_map = {"24h": 1, "48h": 2, "7d": 7, "all": None}
        if args.window not in window_map:
            fail("window must be 24h|48h|7d|all")
        basis = getattr(args, "basis", None) or "event_date"
        if basis not in ("event_date", "published_at", "discovered_at"):
            fail("basis must be event_date|published_at|discovered_at")
        window_days = window_map[args.window]
        _now = datetime.now(timezone.utc)
        window_start = None
        window_date = None
        if window_days is not None:
            window_start = (_now - timedelta(days=window_days)).isoformat(timespec="seconds")
            # Date granularity for event_date comparison: a 24h window covers the
            # previous calendar day and today, since event_date is stored at day precision.
            window_date = (_now - timedelta(days=window_days)).date().isoformat()
        tid = args.id or ""
        link_rows = conn.execute(
            'SELECT event_id FROM tracker_events WHERE tracker_id = ?', (tid,)
        ).fetchall()
        event_ids = [r[0] for r in link_rows]
        if not event_ids:
            emit(ok=True, tracker_id=tid, events=[], message="No linked events")
            conn.close()
            return
        # Status baselines ("still no release date", "still unpriced") are not news:
        # report only changes. Baseline events stay in the archive and are excluded
        # from every report window. Log a new event when the status actually changes.
        baseline_ids = {
            r[0] for r in conn.execute(
                "SELECT event_id FROM events WHERE COALESCE(report_policy,'normal')='baseline'"
            )
        }
        excluded_baseline = len([i for i in event_ids if i in baseline_ids])
        event_ids = [i for i in event_ids if i not in baseline_ids]
        if not event_ids:
            emit(ok=True, tracker_id=tid, events=[], backfill=[], upcoming=[],
                 count=0, backfill_count=0, upcoming_count=0,
                 excluded_baseline=excluded_baseline,
                 message="Only baseline/status items in scope; no in-window changes")
            conn.close()
            return
        placeholders = ",".join("?" for _ in event_ids)
        today_date = _now.date().isoformat()

        def expand(rows):
            src_cache: dict[str, dict[str, Any]] = {}
            out = []
            for row in rows:
                ev = row_to_dict("events", row)
                src_ids = ev.get("sources") or []
                sources = []
                for sid in src_ids:
                    if sid not in src_cache:
                        srow = conn.execute(
                            'SELECT * FROM sources WHERE source_id = ?', (sid,)
                        ).fetchone()
                        src_cache[sid] = row_to_dict("sources", srow) if srow else {}
                    s = src_cache[sid]
                    sources.append({
                        "source_id": sid,
                        "source_name": s.get("source_name", ""),
                        "source_url": s.get("source_url", ""),
                        "source_level": s.get("source_level", ""),
                        "independence_group": s.get("independence_group", ""),
                        "publication_date": s.get("publication_date"),
                        "platform": s.get("platform"),
                        "region": s.get("region"),
                        "account_handle": s.get("account_handle"),
                    })
                ev["sources_expanded"] = sources
                out.append(ev)
            return out

        # 1) Main list: events whose own date falls inside the window.
        if not window_start:
            raw = conn.execute(
                f'SELECT * FROM events WHERE event_id IN ({placeholders})', event_ids
            ).fetchall()
            backfill_rows = []
            upcoming_rows = []
        elif basis == "discovered_at":
            raw = conn.execute(
                f'SELECT * FROM events WHERE event_id IN ({placeholders}) '
                'AND discovered_at >= ?',
                event_ids + [window_start],
            ).fetchall()
            backfill_rows = []
            upcoming_rows = []
        elif basis == "published_at":
            raw = conn.execute(
                f'SELECT * FROM events WHERE event_id IN ({placeholders}) '
                "AND COALESCE(substr(published_at,1,10), substr(event_date,1,10), '') >= ? "
                "AND COALESCE(substr(published_at,1,10), substr(event_date,1,10), '') <= ?",
                event_ids + [window_date, today_date],
            ).fetchall()
            backfill_rows = []
            upcoming_rows = []
        else:  # event_date (default): what actually happened in the window
            raw = conn.execute(
                f'SELECT * FROM events WHERE event_id IN ({placeholders}) '
                "AND COALESCE(substr(event_date,1,10), '') >= ? "
                "AND COALESCE(substr(event_date,1,10), '') <= ?",
                event_ids + [window_date, today_date],
            ).fetchall()
            # Dated earlier but logged in this window: late additions, not news.
            backfill_rows = conn.execute(
                f'SELECT * FROM events WHERE event_id IN ({placeholders}) '
                'AND discovered_at >= ? '
                "AND COALESCE(substr(event_date,1,10), '') < ?",
                event_ids + [window_start, window_date],
            ).fetchall()
            # Dated in the future: scheduled items, not things that happened.
            upcoming_rows = conn.execute(
                f'SELECT * FROM events WHERE event_id IN ({placeholders}) '
                "AND COALESCE(substr(event_date,1,10), '') > ?",
                event_ids + [today_date],
            ).fetchall()

        events_out = expand(raw)
        backfill_out = expand(backfill_rows)
        upcoming_out = expand(upcoming_rows)
        for e in backfill_out:
            e["in_window"] = False
        for e in upcoming_out:
            e["in_window"] = False
        for e in events_out:
            e["in_window"] = True

        # Cross-report dedup (report watermark). An event already shown in a
        # previous report is pulled out of the body and returned separately in
        # "already_reported", so the report can mention the dedup count in
        # Execution Notes without reprinting old news. One exception: if the
        # event was updated AFTER it was reported (a revision newer than
        # reported_at), its state genuinely changed and it is re-reported with
        # changed_since_report=true. Audit bases (discovered_at/published_at)
        # keep the full list so history stays inspectable.
        already_reported_out: list[dict[str, Any]] = []
        # Weekly roundups pass --include-reported: every event dated inside the
        # window belongs in the body, regardless of reported_at. "Old news" is
        # not a concept for a whole-week summary. Daily reports omit the flag
        # and keep the watermark dedup.
        include_reported = getattr(args, "include_reported", False)
        if basis == "event_date" and not include_reported:
            kept: list[dict[str, Any]] = []
            rev_cache: dict[str, str | None] = {}
            for e in events_out:
                ra = e.get("reported_at")
                if not ra:
                    e["changed_since_report"] = False
                    kept.append(e)
                    continue
                eid = e["event_id"]
                if eid not in rev_cache:
                    rrow = conn.execute(
                        "SELECT MAX(revised_at) FROM revisions "
                        "WHERE table_name='events' AND record_id=?", (eid,)
                    ).fetchone()
                    rev_cache[eid] = rrow[0] if rrow else None
                latest_rev = rev_cache[eid]
                if latest_rev and latest_rev > ra:
                    e["changed_since_report"] = True
                    kept.append(e)
                else:
                    e["changed_since_report"] = False
                    already_reported_out.append(e)
            events_out = kept
        for e in already_reported_out:
            e["in_window"] = False

        # Excerpt grouping: one interview or announcement is often split into
        # several media pieces. Derived pieces carry origin_event_id; they are
        # folded into the origin under "excerpts" so a report can show the latest
        # disclosed detail while still pointing back to the original source event.
        all_lists = (events_out, backfill_out, upcoming_out)
        by_id: dict[str, dict[str, Any]] = {}
        for lst in all_lists:
            for e in lst:
                by_id[e["event_id"]] = e
        excerpts_by_origin: dict[str, list[dict[str, Any]]] = {}
        orphans: list[dict[str, Any]] = []
        for lst in all_lists:
            kept = []
            for e in lst:
                origin = e.get("origin_event_id")
                if origin and origin != e["event_id"]:
                    if origin in by_id:
                        excerpts_by_origin.setdefault(origin, []).append(e)
                        if e.get("in_window"):
                            by_id[origin]["derived_in_window"] = True
                    else:
                        orphans.append(e)  # origin outside this tracker's window
                    continue
                kept.append(e)
            lst[:] = kept
        events_out.extend(orphans)
        for origin_id, items in excerpts_by_origin.items():
            items.sort(key=lambda x: (x.get("event_date") or ""), reverse=True)
            by_id[origin_id]["excerpts"] = items
        # A background event that gained a fresh excerpt belongs in this window.
        for ev in list(backfill_out):
            if ev.get("derived_in_window"):
                backfill_out.remove(ev)
                ev["in_window"] = True
                ev["promoted_by_excerpt"] = True
                events_out.append(ev)
        excerpt_count = sum(len(v) for v in excerpts_by_origin.values())

        def sort_events(lst, newest_first=True):
            rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
            # Secondary key: importance asc (critical first). Primary key: date.
            lst.sort(key=lambda e: rank.get(e.get("importance", ""), 9))
            lst.sort(key=lambda e: (e.get("event_date") or ""), reverse=newest_first)
            return lst

        sort_events(events_out)
        sort_events(backfill_out)
        sort_events(upcoming_out, newest_first=False)
        emit(ok=True, tracker_id=tid, window=args.window, basis=basis,
             excluded_baseline=excluded_baseline,
             window_start=window_start, window_date=window_date, today=today_date,
             count=len(events_out), events=events_out, excerpt_count=excerpt_count,
             already_reported_count=len(already_reported_out),
             already_reported=already_reported_out,
             backfill_count=len(backfill_out), backfill=backfill_out,
             upcoming_count=len(upcoming_out), upcoming=upcoming_out)

    elif args.entity == "export":
        out = args.out or str(DATA_DIR / "export.json")
        data = {"exported_at": now_utc(), "tables": {}}
        for table in TABLES:
            if table == "counters":
                continue
            data["tables"][table] = list_rows(conn, table, None, 100000)
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        emit(ok=True, out=out, message="Export complete")

    conn.close()


if __name__ == "__main__":
    try:
        main()
    except json.JSONDecodeError as exc:
        fail(f"Invalid JSON payload: {exc}")
    except sqlite3.Error as exc:
        fail(f"Database error: {exc}")
