#!/usr/bin/env python3
"""Reports for Tahir Terminal V5 (ideas 23,24,25,26,27,30).

Fresh code for this terminal only. Signal estimate hai, guarantee nahi.
"""
import csv
from datetime import datetime
from pathlib import Path

import signal_checks as sc


def _stats(rows):
    total = len([r for r in rows if r["result"] in ("WIN", "LOSS")])
    win = sum(1 for r in rows if r["result"] == "WIN")
    loss = sum(1 for r in rows if r["result"] == "LOSS")
    pct = round(100 * win / total) if total else 0
    return total, win, loss, pct


def _best_worst(rows):
    rep = sc.asset_win_report(rows)
    if not rep:
        return "-", "-"
    best = max(rep.items(), key=lambda kv: kv[1]["win_pct"])
    worst = min(rep.items(), key=lambda kv: kv[1]["win_pct"])
    return f"{best[0]} ({best[1]['win_pct']}%)", f"{worst[0]} ({worst[1]['win_pct']}%)"


# ---------- 23. Daily Report ----------
def daily_report(results_path, reports_dir, date_str=None):
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    rows = [r for r in sc.read_results(results_path) if r["date"] == date_str]
    total, win, loss, pct = _stats(rows)
    best, worst = _best_worst(rows)
    lines = [
        f"TAHIR TERMINAL - Daily Report {date_str}",
        "Signal estimate hai. Profit ki guarantee nahi.",
        f"Total results: {total} | WIN: {win} | LOSS: {loss} | Win%: {pct}%",
        f"Best asset: {best}",
        f"Worst asset: {worst}",
        "",
    ]
    for r in rows:
        lines.append(f"{r['time']} | {r['asset']} | {r['direction']} | {r['result']} | {r['wajah']}")
    out = Path(reports_dir)
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"daily_{date_str}.txt"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


# ---------- 24. Weekly Report ----------
def weekly_report(results_path, reports_dir, when=None):
    if when is None:
        when = datetime.now()
    iso = when.isocalendar()
    label = f"{iso[0]}-W{iso[1]:02d}"
    all_rows = sc.read_results(results_path)
    rows = []
    for r in all_rows:
        try:
            d = datetime.strptime(r["date"], "%Y-%m-%d")
        except Exception:
            continue
        di = d.isocalendar()
        if (di[0], di[1]) == (iso[0], iso[1]):
            rows.append(r)
    total, win, loss, pct = _stats(rows)
    best, worst = _best_worst(rows)
    lines = [
        f"TAHIR TERMINAL - Weekly Report {label}",
        "Signal estimate hai. Profit ki guarantee nahi.",
        f"Total results: {total} | WIN: {win} | LOSS: {loss} | Win%: {pct}%",
        f"Best asset: {best}",
        f"Worst asset: {worst}",
    ]
    out = Path(reports_dir)
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"weekly_{label}.txt"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


# ---------- 25. Win/Loss Graph (ASCII) ----------
def winloss_graph(results_path, last_n=20):
    rows = [r for r in sc.read_results(results_path) if r["result"] in ("WIN", "LOSS")][-last_n:]
    if not rows:
        return ["Win/Loss Graph: abhi koi result record nahi hai."]
    lines = [f"Win/Loss Graph (aakhri {len(rows)} results, W=WIN L=LOSS):"]
    # cumulative score line
    score = 0
    pts = []
    for r in rows:
        score += 1 if r["result"] == "WIN" else -1
        pts.append(score)
    lo, hi = min(pts + [0]), max(pts + [0])
    height = max(1, hi - lo + 1)
    for level in range(hi, lo - 1, -1):
        row = "".join("*" if p == level else ("-" if level == 0 else " ") for p in pts)
        lines.append(f"{level:+3d} |{row}")
    lines.append("    " + "".join("W" if r["result"] == "WIN" else "L" for r in rows))
    total, win, loss, pct = _stats(rows)
    lines.append(f"WIN {win} | LOSS {loss} | Win% {pct}%")
    return lines


# ---------- 26. History Search ----------
def history_search(results_path, date_str=None, asset=None):
    rows = sc.read_results(results_path)
    out = []
    for r in rows:
        if date_str and r["date"] != date_str:
            continue
        if asset and asset.upper() not in r["asset"].upper():
            continue
        out.append(r)
    return out


def format_history(rows):
    if not rows:
        return ["History: koi record nahi mila."]
    lines = [f"History: {len(rows)} records mile."]
    for r in rows:
        lines.append(f"{r['date']} {r['time']} | {r['asset']} | {r['direction']} | {r['result']} | {r['wajah']}")
    return lines


# ---------- 27. Excel Export ----------
def export_excel(results_path, out_path):
    """Return (path_or_none, note). openpyxl na ho to CSV fallback."""
    rows = sc.read_results(results_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Results"
        ws.append(["date", "time", "asset", "direction", "result", "wajah"])
        for r in rows:
            ws.append([r["date"], r["time"], r["asset"], r["direction"], r["result"], r["wajah"]])
        wb.save(out)
        return out, f"Excel export ho gaya: {out.name} ({len(rows)} rows)"
    except Exception:
        csv_path = out.with_suffix(".csv")
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "time", "asset", "direction", "result", "wajah"])
            for r in rows:
                w.writerow([r["date"], r["time"], r["asset"], r["direction"], r["result"], r["wajah"]])
        return csv_path, f"openpyxl nahi mila, CSV fallback ban gaya: {csv_path.name} ({len(rows)} rows)"


# ---------- 30. Print Friendly List ----------
def print_friendly_list(signals, config, out_path):
    lines = []
    lines.append("=" * 60)
    lines.append("TAHIR TERMINAL - PRINT LIST")
    lines.append("Signal estimate hai. Profit ki guarantee nahi.")
    lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"Platform: {config.get('platform','')} | Direction: {config.get('direction','')}")
    lines.append("=" * 60)
    lines.append("")
    for s in signals:
        if s["direction"] == "UP":
            d = "UP"
        elif s["direction"] == "DOWN":
            d = "DOWN"
        else:
            d = s["direction"]
        lines.append(f"{s['no']:02d}.  TIME {s['time']}   {s['asset']}")
        lines.append(f"     SIGNAL: {d}   Confidence: {s['confidence']}   Valid till: {s['expiry']}")
        lines.append(f"     {s.get('wajah','')}")
        lines.append("")
    lines.append("=" * 60)
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p
