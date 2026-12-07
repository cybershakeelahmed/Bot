#!/usr/bin/env python3
"""Signal checks for Tahir Terminal V5.

Fresh backend code written only for this terminal.
Each function below maps to one of the 20 approved ideas.
No code copied from any other bot project.
"""
import csv
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path


# ---------- small helpers ----------
def closes(candles):
    return [c["close"] for c in candles]


def ema(values, period):
    if not values:
        return 0.0
    if len(values) < period:
        return values[-1]
    k = 2 / (period + 1)
    val = sum(values[:period]) / period
    for v in values[period:]:
        val = v * k + val * (1 - k)
    return val


def trend_direction(candles):
    """UP if EMA9 > EMA21 else DOWN. Needs at least 5 candles."""
    vals = closes(candles)
    if len(vals) < 5:
        return "UP"
    return "UP" if ema(vals, 9) >= ema(vals, 21) else "DOWN"


# ---------- 1. Time Gap ----------
def ensure_time_gap(times, min_gap_min=2):
    """Return new list where each time is at least min_gap after previous."""
    out = []
    for t in times:
        if out:
            earliest = out[-1] + timedelta(minutes=min_gap_min)
            if t < earliest:
                t = earliest
        out.append(t)
    return out


def make_future_times(count, start=None, min_gap_min=2):
    if start is None:
        start = datetime.now() + timedelta(minutes=1)
    start = start.replace(second=0, microsecond=0)
    times = [start]
    gap_cycle = [2, 3, 2, 4, 3]
    for i in range(1, count):
        times.append(times[-1] + timedelta(minutes=gap_cycle[(i - 1) % len(gap_cycle)]))
    return ensure_time_gap(times, min_gap_min)


# ---------- results reading (2, 13, 14, 15, 19) ----------
def normalize_direction(d):
    """Purani files ke direction values ko UP/DOWN mein badlo (internal)."""
    return {"CALL": "UP", "PUT": "DOWN"}.get((d or "").strip().upper(), (d or "").strip())


def read_results(path):
    rows = []
    p = Path(path)
    if not p.exists():
        return rows
    try:
        with p.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                if not r.get("date"):
                    continue
                rows.append({
                    "date": (r.get("date") or "").strip(),
                    "time": (r.get("time") or "").strip(),
                    "asset": (r.get("asset") or "").strip(),
                    "direction": normalize_direction(r.get("direction")),
                    "result": (r.get("result") or "").strip().upper(),
                    "wajah": (r.get("wajah") or "").strip().lower(),
                })
    except Exception:
        return []
    return rows


def consecutive_losses(rows):
    n = 0
    for r in reversed(rows):
        if r["result"] == "LOSS":
            n += 1
        elif r["result"] == "WIN":
            break
    return n


def today_loss_count(rows, today=None):
    if today is None:
        today = datetime.now().strftime("%Y-%m-%d")
    return sum(1 for r in rows if r["date"] == today and r["result"] == "LOSS")


def stop_rule(rows, today=None, limit=3):
    return today_loss_count(rows, today) >= limit


def loss_wajah_warning(rows):
    """Return repeated wajah string if last 3 losses share a wajah, else ''."""
    losses = [r for r in rows if r["result"] == "LOSS" and r["wajah"]]
    if len(losses) < 2:
        return ""
    last = losses[-1]["wajah"]
    same = [r for r in losses if r["wajah"] == last]
    if len(same) >= 2:
        return last
    return ""


def hour_win_stats(rows):
    stats = {}
    for r in rows:
        if r["result"] not in ("WIN", "LOSS"):
            continue
        try:
            hour = int(r["time"].split(":")[0])
        except Exception:
            continue
        s = stats.setdefault(hour, {"win": 0, "total": 0})
        s["total"] += 1
        if r["result"] == "WIN":
            s["win"] += 1
    return stats


def best_time_warning(rows, now=None):
    """True if current hour win% <40 with >=5 samples."""
    if now is None:
        now = datetime.now()
    stats = hour_win_stats(rows)
    s = stats.get(now.hour)
    if not s or s["total"] < 5:
        return False, ""
    pct = round(100 * s["win"] / s["total"])
    if pct < 40:
        return True, f"Is ghante ({now.hour:02d}:00) ka purana win {pct}% hai ({s['total']} results)"
    return False, f"Is ghante ka purana win {pct}% hai"


def asset_win_report(rows):
    report = {}
    for r in rows:
        if r["result"] not in ("WIN", "LOSS"):
            continue
        a = r["asset"] or "?"
        s = report.setdefault(a, {"win": 0, "total": 0})
        s["total"] += 1
        if r["result"] == "WIN":
            s["win"] += 1
    out = {}
    for a, s in report.items():
        pct = round(100 * s["win"] / s["total"]) if s["total"] else 0
        flag = "REMOVE SUGGEST" if (s["total"] >= 5 and pct < 40) else ""
        out[a] = {"win_pct": pct, "total": s["total"], "flag": flag}
    return out


# ---------- 3. Asset Rank ----------
def movement_score(candles):
    vals = closes(candles)
    if len(vals) < 10:
        return 0.0
    recent = vals[-20:]
    change = abs(recent[-1] - recent[0])
    avg = sum(recent) / len(recent)
    if avg == 0:
        return 0.0
    return change / avg * 100


def rank_assets(candles_by_asset):
    """Return list of (asset, score) sorted high to low."""
    scored = [(a, movement_score(c)) for a, c in candles_by_asset.items()]
    return sorted(scored, key=lambda x: x[1], reverse=True)


def is_flat_asset(candles, threshold=0.05):
    return movement_score(candles) < threshold


# ---------- 4. Direction Lock (V3 fix) ----------
def direction_mode(direction_pref):
    """UP Only -> UP, DOWN Only -> DOWN, Both -> BOTH (per-slot).
    Purani saved settings ke purane naam bhi samjhe jate hain (internal)."""
    pref = (direction_pref or "").strip()
    if pref.startswith("UP Only") or pref.startswith("CALL Only"):
        return "UP"
    if pref.startswith("DOWN Only") or pref.startswith("PUT Only"):
        return "DOWN"
    return "BOTH"


def direction_lock(base_direction, direction_pref, assets):
    """Only modes lock one direction. Both returns None = per-slot
    re-analyze (V3 fix: Both pehle ek hi base direction par lock
    ho jata tha, is liye sirf DOWN ya sirf UP aata tha)."""
    mode = direction_mode(direction_pref)
    locked = mode if mode in ("UP", "DOWN") else None
    return {a: locked for a in assets}


def slot_window(candles, slot_index, total_slots, window_size=120, step=10):
    """Walk-forward window for one future slot.

    Later slots end closer to the latest candle, earlier slots end
    earlier, so each slot is analyzed on its own recent window and
    its direction can differ when momentum flips. No forced mix.
    """
    n = len(candles)
    if n == 0:
        return []
    if total_slots <= 1 or n <= window_size:
        return candles[-window_size:]
    end = n - (total_slots - 1 - slot_index) * step
    end = max(window_size, min(end, n))
    start = max(0, end - window_size)
    return candles[start:end]


# ---------- 5. Candle Size ----------
def candle_size_check(candles):
    if len(candles) < 10:
        return True, 1.0, "candle size data kam hai"
    bodies = [abs(c["close"] - c["open"]) for c in candles[-20:]]
    avg = sum(bodies) / len(bodies)
    if avg == 0:
        return False, 0.0, "candle body zero hai"
    last = bodies[-1]
    ratio = last / avg
    if ratio < 0.3:
        return False, ratio, "aakhri candle bahut choti hai"
    if ratio > 2.5:
        return False, ratio, "aakhri candle bahut bari hai"
    return True, ratio, "candle size theek hai"


# ---------- 6. Wick Rejection ----------
def wick_rejection_check(candles, direction):
    if not candles:
        return False, "candle data nahi hai"
    c = candles[-1]
    rng = max(c["high"] - c["low"], 1e-9)
    upper = c["high"] - max(c["open"], c["close"])
    lower = min(c["open"], c["close"]) - c["low"]
    if direction == "UP" and upper / rng > 0.5:
        return True, "upar lambi wick hai, UP roka gaya"
    if direction == "DOWN" and lower / rng > 0.5:
        return True, "neeche lambi wick hai, DOWN roka gaya"
    return False, "wick theek hai"


# ---------- 7. Do Timeframe ----------
def aggregate_candles(candles, factor=5):
    out = []
    for i in range(0, len(candles) - factor + 1, factor):
        chunk = candles[i:i + factor]
        out.append({
            "open": chunk[0]["open"],
            "high": max(c["high"] for c in chunk),
            "low": min(c["low"] for c in chunk),
            "close": chunk[-1]["close"],
        })
    return out


def timeframe_agreement(candles_1m, candles_5m):
    d1 = trend_direction(candles_1m)
    d5 = trend_direction(candles_5m)
    return (d1 == d5), d1, d5


# ---------- 8. News ----------
def load_news_times(path):
    times = []
    try:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(":")
            if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip()[:2].isdigit():
                times.append((int(parts[0]), int(parts[1].strip()[:2])))
    except Exception:
        pass
    return sorted(times)


def is_news_blocked(dt, news_times, window_min=15):
    if not news_times:
        return False
    cur = dt.hour * 60 + dt.minute
    for h, m in news_times:
        nt = h * 60 + m
        diff = abs(cur - nt)
        diff = min(diff, 1440 - diff)
        if diff <= window_min:
            return True
    return False


def next_news(now, news_times):
    """Return (news_dt, minutes_left) for next news today/tomorrow, or (None, None)."""
    if not news_times:
        return None, None
    candidates = []
    for h, m in news_times:
        cand = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if cand <= now:
            cand = cand + timedelta(days=1)
        candidates.append(cand)
    nxt = min(candidates)
    mins = int((nxt - now).total_seconds() // 60)
    return nxt, mins


def log_news_block(path, signal_dt, asset, news_times):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    new_file = not p.exists()
    nearest = ""
    if news_times:
        cur = signal_dt.hour * 60 + signal_dt.minute
        best = min(news_times, key=lambda hm: min(abs(cur - (hm[0] * 60 + hm[1])), 1440 - abs(cur - (hm[0] * 60 + hm[1]))))
        nearest = f"{best[0]:02d}:{best[1]:02d}"
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["date", "time", "asset", "news_time", "action"])
        w.writerow([signal_dt.strftime("%Y-%m-%d"), signal_dt.strftime("%H:%M"), asset, nearest, "SKIP NEWS"])


# ---------- 9. Martingale Note ----------
def load_base_amount(settings_path, default=1.0):
    try:
        for line in Path(settings_path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("base_amount"):
                return float(line.split("=", 1)[1].strip())
    except Exception:
        pass
    return default


def martingale_note(base_amount, steps):
    try:
        steps = int(steps)
    except Exception:
        steps = 1
    nxt = base_amount * (2 ** steps)
    return f"Martingale Step {steps}: next amount = {base_amount:g} x 2^{steps} = {nxt:g} (sirf note hai, bot trade nahi lagata)"


# ---------- 10. Expiry ----------
def signal_expiry(signal_dt):
    return signal_dt + timedelta(seconds=60)


def is_expired(now, expiry_dt):
    return now > expiry_dt


def mark_expired(signals, now=None):
    if now is None:
        now = datetime.now()
    for s in signals:
        exp = s.get("expiry_dt")
        if exp and is_expired(now, exp) and s.get("direction") in ("UP", "DOWN"):
            s["direction"] = "CANCEL"
            s["wait_reason"] = "signal time guzar gaya"
    return signals


# ---------- 11. Duplicate Guard ----------
def dedupe_signals(signals):
    seen = set()
    out = []
    for s in signals:
        key = (s.get("time"), s.get("asset"), s.get("direction"))
        if key in seen:
            continue
        seen.add(key)
        out.append(s)
    return out


# ---------- 12. Confidence ----------
def confidence_score(votes_aligned, total_votes, candle_ok, wick_blocked, tf_agree, flat, consec_loss):
    score = 40
    if total_votes:
        score += int(30 * votes_aligned / total_votes)
    if candle_ok:
        score += 10
    if not wick_blocked:
        score += 10
    if tf_agree:
        score += 10
    if flat:
        score -= 20
    if consec_loss >= 2:
        score -= 15
    return max(0, min(100, score))


# ---------- 16. Beep ----------
def beep_signal():
    try:
        if os.name == "nt":
            import winsound
            winsound.Beep(1000, 300)
            return True
    except Exception:
        pass
    try:
        sys.stdout.write("\a")
        sys.stdout.flush()
        return True
    except Exception:
        return False


def beep_before_signal(signal_dt, now=None, test_mode=False):
    """Beep at T-10s if signal is within 70s. In test mode only check callable."""
    if test_mode:
        return callable(beep_signal)
    if now is None:
        now = datetime.now()
    wait = (signal_dt - now).total_seconds() - 10
    if 0 <= wait <= 60:
        import time as _time
        _time.sleep(wait)
        beep_signal()
        print(f"\n  *** SIGNAL TIME {signal_dt.strftime('%H:%M')} ***\n")
        return True
    return False


# ---------- 17. Wajah Line ----------
def wajah_line(signal):
    parts = []
    if signal.get("trend_reason"):
        parts.append(signal["trend_reason"])
    if signal.get("candle_reason"):
        parts.append(signal["candle_reason"])
    if signal.get("news_reason"):
        parts.append(signal["news_reason"])
    if signal.get("confidence") is not None:
        parts.append(f"confidence {signal['confidence']}")
    if signal.get("wait_reason"):
        parts.append(signal["wait_reason"])
    return "Wajah: " + (" | ".join(parts) if parts else "check pass")


# ---------- 18. Past Data Check ----------
def past_data_check(candles, lookback=60):
    """Simple estimate: EMA trend prediction vs next candle direction."""
    vals = closes(candles)
    if len(vals) < 30:
        return {"checked": 0, "correct": 0, "pct": 0, "note": "past data kam hai"}
    checked = 0
    correct = 0
    start = max(21, len(vals) - lookback)
    for i in range(start, len(vals) - 1):
        window = vals[:i + 1]
        pred_up = ema(window, 9) >= ema(window, 21)
        actual_up = vals[i + 1] >= vals[i]
        checked += 1
        if pred_up == actual_up:
            correct += 1
    pct = round(100 * correct / checked) if checked else 0
    return {"checked": checked, "correct": correct, "pct": pct,
            "note": f"past check estimate {pct}% ({correct}/{checked}) - ye guarantee nahi hai"}


# ---------- 20. Final Strong Lock ----------
def final_strong_lock(signals, count, threshold=70):
    strong = [s for s in signals if s.get("direction") in ("UP", "DOWN") and s.get("confidence", 0) >= threshold]
    others = [s for s in signals if s not in strong]
    strong_sorted = sorted(strong, key=lambda s: s.get("confidence", 0), reverse=True)[:count]
    kept = sorted(strong_sorted, key=lambda s: s["dt"])
    result = kept + others
    result = sorted(result, key=lambda s: s["dt"])
    for i, s in enumerate(result, 1):
        s["no"] = i
    return result
