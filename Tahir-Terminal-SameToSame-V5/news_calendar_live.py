"""Live news calendar for Tahir Terminal V5 (fresh code for this bot only).

Source: Forex Factory free weekly calendar JSON.
Only High impact events are used. Event times are converted to
Pakistan Time (PKT = UTC+5, Pakistan has no daylight saving).
Live times are merged with the manual times in data/news_times.txt.
If the fetch fails, the old file is used and the bot keeps running.
"""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CALENDAR_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
PKT = timezone(timedelta(hours=5))
LIVE_MARKER = "# --- LIVE CALENDAR (auto) ---"
FALLBACK_MSG = "Live calendar nahi mila, purani file use ho rahi hai"


def fetch_calendar_json(url=CALENDAR_URL, timeout=8):
    """Return parsed JSON list, or None on any failure. Never raises."""
    if os.environ.get("TAHIR_FORCE_OFFLINE") == "1":
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
        if isinstance(data, list):
            return data
    except Exception:
        pass
    return None


def parse_high_impact_times(events):
    """Return sorted deduped [(hour, minute), ...] in PKT for High events."""
    times = set()
    for ev in events or []:
        try:
            if str(ev.get("impact", "")).strip().lower() != "high":
                continue
            raw = str(ev.get("date", "")).strip()
            if not raw:
                continue
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            pkt = dt.astimezone(PKT)
            times.add((pkt.hour, pkt.minute))
        except Exception:
            continue
    return sorted(times)


def _read_lines(path):
    try:
        return Path(path).read_text(encoding="utf-8").splitlines()
    except Exception:
        return []


def _manual_section(lines):
    """Lines before the LIVE marker are the manual section (kept as-is)."""
    out = []
    for line in lines:
        if line.strip() == LIVE_MARKER:
            break
        out.append(line)
    return out


def merge_and_save(news_file, live_times):
    """Preserve manual section, rewrite live section, return merged times."""
    path = Path(news_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    manual = _manual_section(_read_lines(path))
    stamp = datetime.now(PKT).strftime("%Y-%m-%d %H:%M PKT")
    lines = list(manual)
    if lines and lines[-1].strip() != "":
        lines.append("")
    lines.append(LIVE_MARKER)
    lines.append(f"# Forex Factory High impact, PKT times, fetched {stamp}")
    lines.append("# Ye section har live generation par auto update hoti hai.")
    for h, m in live_times:
        lines.append(f"{h:02d}:{m:02d}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return merged_times(path)


def merged_times(news_file):
    """All HH:MM times (manual + live) from the file, sorted deduped."""
    times = set()
    for line in _read_lines(news_file):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split(":")
        if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip()[:2].isdigit():
            times.add((int(parts[0]), int(parts[1].strip()[:2])))
    return sorted(times)


def get_live_news_times(news_file, timeout=8):
    """Fetch live calendar, merge into file, return (times, source, status).

    source is "Live Calendar" on success, "File" on fallback.
    status is "" on success, FALLBACK_MSG on fallback.
    """
    events = fetch_calendar_json(timeout=timeout)
    if events is None:
        return merged_times(news_file), "File", FALLBACK_MSG
    live_times = parse_high_impact_times(events)
    times = merge_and_save(news_file, live_times)
    return times, "Live Calendar", ""

def parse_events(events, include_medium=False):
    """Return sorted [(hour, minute, currency, impact)] in PKT.
    High always; Medium only if include_medium. Currency may be ''."""
    out = set()
    for ev in events or []:
        try:
            impact = str(ev.get("impact", "")).strip().lower()
            if impact != "high" and not (include_medium and impact == "medium"):
                continue
            raw = str(ev.get("date", "")).strip()
            if not raw:
                continue
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            pkt = dt.astimezone(PKT)
            cur = str(ev.get("currency", "") or ev.get("country", "")).strip().upper()
            out.add((pkt.hour, pkt.minute, cur, impact.capitalize()))
        except Exception:
            continue
    return sorted(out)


def merged_events(news_file):
    """Events from file: manual HH:MM lines -> currency None (block all);
    live lines 'HH:MM CUR' -> that currency only."""
    events = set()
    in_live = False
    for line in _read_lines(news_file):
        s = line.strip()
        if s == LIVE_MARKER:
            in_live = True
            continue
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        hm = parts[0].split(":")
        if len(hm) == 2 and hm[0].isdigit() and hm[1][:2].isdigit():
            cur = parts[1].upper() if (in_live and len(parts) > 1) else None
            events.add((int(hm[0]), int(hm[1][:2]), cur, "High"))
    return sorted(events, key=lambda e: (e[0], e[1]))


def merge_and_save_events(news_file, live_events):
    """Preserve manual section, rewrite live section with currency."""
    path = Path(news_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    manual = _manual_section(_read_lines(path))
    stamp = datetime.now(PKT).strftime("%Y-%m-%d %H:%M PKT")
    lines = list(manual)
    if lines and lines[-1].strip() != "":
        lines.append("")
    lines.append(LIVE_MARKER)
    lines.append(f"# Forex Factory High(+Medium option) impact, PKT times, fetched {stamp}")
    lines.append("# Format: HH:MM CURRENCY (currency wali news sirf us pair ko rokti hai)")
    for h, m, cur, _imp in live_events:
        lines.append(f"{h:02d}:{m:02d} {cur}" if cur else f"{h:02d}:{m:02d}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return merged_events(path)


def get_live_news_events(news_file, timeout=8, include_medium=False):
    """Return (events, source, status). events=[(h,m,currency,impact)]."""
    events = fetch_calendar_json(timeout=timeout)
    if events is None:
        return merged_events(news_file), "File", FALLBACK_MSG
    live_events = parse_events(events, include_medium=include_medium)
    ev = merge_and_save_events(news_file, live_events)
    return ev, "Live Calendar", ""

