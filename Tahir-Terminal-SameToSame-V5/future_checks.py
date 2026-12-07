#!/usr/bin/env python3
"""Future checks for Tahir Terminal V5 (30 approved future ideas).

Fresh code written only for this terminal. No code copied from any
other bot project. Honest limits:
- Movement data is the Binance BTCUSDT free proxy, not a Quotex feed.
- Payout is a MANUAL entry by sir in settings.txt. Bot does not know
  the real Quotex payout.
- Pair-opposite check only has the single proxy + results history.
Signal estimate hai, profit ki koi guarantee nahi.
"""
import json
import os
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import signal_checks as sc


# ---------- settings ----------
DEFAULTS = {
    "base_amount": "1",
    "session_windows": "13:00-17:00,18:30-23:00",
    "volatility_min": "0.02",
    "volatility_max": "0.60",
    "trend_min": "25",
    "payout_percent": "",
    "payout_min": "70",
    "daily_amount_limit": "0",
    "loss_pause_count": "2",
    "loss_pause_minutes": "30",
    "news_medium": "off",
    "countdown": "on",
    "excel_export": "on",
    "backup_keep": "5",
}


def load_settings(path):
    s = dict(DEFAULTS)
    try:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            s[k.strip()] = v.strip()
    except Exception:
        pass
    return s


def _f(s, key, default):
    try:
        return float(s.get(key, default))
    except Exception:
        return float(default)


def _i(s, key, default):
    try:
        return int(float(s.get(key, default)))
    except Exception:
        return int(default)


# ---------- 1. Session Time Filter ----------
def parse_session_windows(text):
    windows = []
    for part in str(text).split(","):
        part = part.strip()
        if "-" not in part:
            continue
        a, b = part.split("-", 1)
        try:
            ah, am = a.strip().split(":")
            bh, bm = b.strip().split(":")
            windows.append((int(ah) * 60 + int(am), int(bh) * 60 + int(bm)))
        except Exception:
            continue
    return windows


def session_check(dt, settings, test_mode=False):
    """Return (ok, reason). TEST mode: note only, never blocks."""
    if test_mode:
        return True, "session check TEST mein note only hai"
    windows = parse_session_windows(settings.get("session_windows", ""))
    if not windows:
        return True, "session windows set nahi hain"
    cur = dt.hour * 60 + dt.minute
    for a, b in windows:
        if a <= cur <= b:
            return True, "session time theek hai (London/NY window)"
    return False, "session dead time hai (London/NY window se bahar)"


# ---------- 2. Volatility Meter ----------
def volatility_pct(candles, period=14):
    if len(candles) < 3:
        return 0.0
    trs = []
    for i in range(1, len(candles)):
        c, p = candles[i], candles[i - 1]
        tr = max(c["high"] - c["low"], abs(c["high"] - p["close"]), abs(c["low"] - p["close"]))
        trs.append(tr)
    atr = sum(trs[-period:]) / min(period, len(trs))
    price = candles[-1]["close"] or 1.0
    return atr / price * 100


def volatility_check(candles, settings):
    v = volatility_pct(candles)
    lo = _f(settings, "volatility_min", 0.02)
    hi = _f(settings, "volatility_max", 0.60)
    if v < lo:
        return False, v, f"volatility {v:.3f}% bahut kam hai"
    if v > hi:
        return False, v, f"volatility {v:.3f}% bahut zyada hai"
    return True, v, f"volatility {v:.3f}% theek hai"


# ---------- 3. Trend Strength ----------
def trend_strength(candles):
    """ADX-lite 0-100: EMA separation + slope consistency."""
    vals = sc.closes(candles)
    if len(vals) < 25:
        return 0
    e9 = sc.ema(vals, 9)
    e21 = sc.ema(vals, 21)
    price = vals[-1] or 1.0
    sep = abs(e9 - e21) / price * 100  # % separation
    # slope: EMA9 now vs EMA9 10 candles ago
    e9_old = sc.ema(vals[:-10], 9)
    slope = abs(e9 - e9_old) / price * 100
    score = min(100, int(sep * 120 + slope * 80))
    return score


def trend_strength_check(candles, settings):
    s = trend_strength(candles)
    lo = _i(settings, "trend_min", 25)
    if s < lo:
        return False, s, f"trend strength {s} kamzor hai"
    return True, s, f"trend strength {s} theek hai"


# ---------- 4. Support / Resistance ----------
def support_resistance(candles, lookback=50):
    seg = candles[-lookback:] if len(candles) >= 5 else candles
    if not seg:
        return 0.0, 0.0
    return min(c["low"] for c in seg), max(c["high"] for c in seg)


def sr_check(candles, direction, near_pct=0.05):
    """Block UP right under resistance / DOWN right above support."""
    if len(candles) < 10:
        return True, "S/R data kam hai"
    sup, res = support_resistance(candles[:-1] or candles)
    price = candles[-1]["close"]
    if price == 0:
        return True, "S/R price zero hai"
    dist_res = abs(res - price) / price * 100
    dist_sup = abs(price - sup) / price * 100
    if direction == "UP" and dist_res <= near_pct and price < res:
        return False, "price resistance ke bilkul paas hai, UP roka gaya"
    if direction == "DOWN" and dist_sup <= near_pct and price > sup:
        return False, "price support ke bilkul paas hai, DOWN roka gaya"
    return True, "S/R check theek hai"


# ---------- 5. Breakout ----------
def breakout_check(candles, direction):
    """Return (confirmed, reason). Neutral if no break."""
    if len(candles) < 12:
        return False, "breakout data kam hai"
    prior = candles[-21:-1] if len(candles) >= 21 else candles[:-1]
    res = max(c["high"] for c in prior)
    sup = min(c["low"] for c in prior)
    close = candles[-1]["close"]
    if direction == "UP" and close > res:
        return True, "resistance break hua, UP confirm"
    if direction == "DOWN" and close < sup:
        return True, "support break hua, DOWN confirm"
    return False, "breakout nahi hua (neutral)"


# ---------- 6. MACD Vote ----------
def _ema_series(values, period):
    if not values:
        return []
    k = 2 / (period + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def macd_vote(candles):
    vals = sc.closes(candles)
    if len(vals) < 35:
        return 0, "MACD data kam hai"
    fast = _ema_series(vals, 12)
    slow = _ema_series(vals, 26)
    macd_line = [f - s for f, s in zip(fast, slow)]
    signal_line = _ema_series(macd_line, 9)
    hist = macd_line[-1] - signal_line[-1]
    vote = 1 if hist > 0 else (-1 if hist < 0 else 0)
    return vote, f"MACD hist {hist:.4f} -> {'UP' if vote > 0 else 'DOWN' if vote < 0 else 'flat'}"


# ---------- 7. Bollinger Band Vote ----------
def bollinger_vote(candles, period=20, mult=2.0):
    vals = sc.closes(candles)
    if len(vals) < period:
        return 0, "Bollinger data kam hai"
    seg = vals[-period:]
    mean = sum(seg) / period
    var = sum((v - mean) ** 2 for v in seg) / period
    sd = var ** 0.5
    upper, lower = mean + mult * sd, mean - mult * sd
    price = vals[-1]
    if price > upper:
        return 1, "price upper band se bahar hai (breakout side, UP vote)"
    if price < lower:
        return -1, "price lower band se bahar hai (breakout side, DOWN vote)"
    vote = 1 if price >= mean else -1
    return vote, f"price band ke andar, middle ke {'upar' if vote > 0 else 'neeche'} hai"


# ---------- 8. Stochastic Vote ----------
def stochastic_vote(candles, period=14):
    if len(candles) < period:
        return 0, "Stochastic data kam hai"
    seg = candles[-period:]
    hi = max(c["high"] for c in seg)
    lo = min(c["low"] for c in seg)
    if hi == lo:
        return 0, "Stochastic flat hai"
    k = (candles[-1]["close"] - lo) / (hi - lo) * 100
    if k > 80:
        return 0, f"Stochastic {k:.0f} overbought hai (neutral, ehtiyat note)"
    if k < 20:
        return 0, f"Stochastic {k:.0f} oversold hai (neutral, ehtiyat note)"
    return (1 if k >= 50 else -1), f"Stochastic {k:.0f}"


# ---------- 9. RSI Divergence ----------
def _rsi_series(values, period=14):
    out = []
    for i in range(len(values)):
        if i < period:
            out.append(50.0)
            continue
        seg = values[i - period:i + 1]
        gains = sum(max(seg[j] - seg[j - 1], 0) for j in range(1, len(seg)))
        losses = sum(max(seg[j - 1] - seg[j], 0) for j in range(1, len(seg)))
        if losses == 0:
            out.append(100.0)
        else:
            rs = (gains / period) / (losses / period)
            out.append(100 - 100 / (1 + rs))
    return out


def rsi_divergence_check(candles, lookback=14):
    """Block if price slope and RSI slope clearly opposite."""
    vals = sc.closes(candles)
    if len(vals) < lookback + 15:
        return True, "divergence data kam hai"
    rsi_s = _rsi_series(vals)
    price_slope = vals[-1] - vals[-lookback]
    rsi_slope = rsi_s[-1] - rsi_s[-lookback]
    if price_slope > 0 and rsi_slope < -5:
        return False, "RSI divergence hai (price up, RSI down)"
    if price_slope < 0 and rsi_slope > 5:
        return False, "RSI divergence hai (price down, RSI up)"
    return True, "divergence nahi hai"


# ---------- 10. Candle Pattern Vote (hamare apne patterns) ----------
def candle_pattern_vote(candles):
    """Own fresh patterns: engulfing, hammer, shooting star, doji.
    Ye video ke patterns nahi hain, hamara apna check hai."""
    if len(candles) < 2:
        return 0, "pattern data kam hai"
    prev, cur = candles[-2], candles[-1]
    rng = max(cur["high"] - cur["low"], 1e-9)
    body = abs(cur["close"] - cur["open"])
    upper = cur["high"] - max(cur["open"], cur["close"])
    lower = min(cur["open"], cur["close"]) - cur["low"]
    if body / rng < 0.1:
        return 0, "Doji candle hai (neutral)"
    # engulfing
    if prev["close"] < prev["open"] and cur["close"] > cur["open"] and cur["close"] >= prev["open"] and cur["open"] <= prev["close"]:
        return 1, "Bullish Engulfing pattern hai"
    if prev["close"] > prev["open"] and cur["close"] < cur["open"] and cur["close"] <= prev["open"] and cur["open"] >= prev["close"]:
        return -1, "Bearish Engulfing pattern hai"
    if lower / rng > 0.6 and body / rng < 0.35:
        return 1, "Hammer pattern hai"
    if upper / rng > 0.6 and body / rng < 0.35:
        return -1, "Shooting Star pattern hai"
    return (1 if cur["close"] >= cur["open"] else -1), "koi khaas pattern nahi, candle color vote"


# ---------- 11. Teen Timeframe ----------
def three_timeframe_agreement(candles_1m, candles_5m, candles_15m):
    d1 = sc.trend_direction(candles_1m)
    d5 = sc.trend_direction(candles_5m)
    d15 = sc.trend_direction(candles_15m)
    return (d1 == d5 == d15), d1, d5, d15


# ---------- 12. EMA Fresh Cross ----------
def ema_fresh_cross(candles, within=5):
    vals = sc.closes(candles)
    if len(vals) < 30:
        return False, "EMA cross data kam hai"
    def diff_at(end):
        seg = vals[:end]
        return sc.ema(seg, 9) - sc.ema(seg, 21)
    now_diff = diff_at(len(vals))
    for back in range(1, within + 1):
        old = diff_at(len(vals) - back)
        if (old <= 0 < now_diff) or (old >= 0 > now_diff):
            return True, f"EMA fresh cross {back} candle pehle hua (strong note)"
    return False, "EMA fresh cross nahi hai"


# ---------- 13. Pair Opposite (proxy limit documented) ----------
def pair_opposite_check(assets, candles_1m, candles_5m):
    """Honest limit: sirf ek BTCUSDT proxy hai, har pair ka alag feed
    nahi hai. Check: 2+ USD pairs select hon aur proxy ke 1m/5m
    trend alag hon to confusion note. Single asset par pass."""
    usd_assets = [a for a in assets if "USD" in a.upper()]
    if len(usd_assets) < 2:
        return True, "pair opposite check: single/USD kam hai (proxy limit)"
    d1 = sc.trend_direction(candles_1m)
    d5 = sc.trend_direction(candles_5m)
    if d1 != d5:
        return False, "USD pairs confusion: proxy 1m/5m ulta hain (proxy limit)"
    return True, "pair opposite check theek hai (proxy limit)"


# ---------- 14. Best 3 Asset ----------
def best3_assets(assets, candles_1m, rows):
    """Rank by results win-rate (if data) else proxy movement note.
    Honest: movement sirf ek proxy se hai, sab assets ka ek hi proxy."""
    report = sc.asset_win_report(rows)
    move = sc.movement_score(candles_1m)
    scored = []
    for a in assets:
        s = report.get(a, {"win_pct": 50, "total": 0})
        score = s["win_pct"] + min(20, move * 10) if s["total"] >= 3 else 50 + min(20, move * 10)
        scored.append((a, round(score, 1), s["total"]))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:3]


# ---------- 15. Worst Asset Auto Skip ----------
def worst_asset_skip(rows, asset, need=3):
    """True if last `need` results for asset are all LOSS."""
    mine = [r for r in rows if r["asset"] == asset and r["result"] in ("WIN", "LOSS")]
    if len(mine) < need:
        return False, ""
    last = mine[-need:]
    if all(r["result"] == "LOSS" for r in last):
        return True, f"{asset} par lagatar {need} LOSS, auto skip"
    return False, ""


# ---------- 16. News Currency Filter ----------
def news_blocked_for_asset(dt, news_events, asset, window_min=15):
    """news_events: [(h, m, currency_or_None, impact)].
    Currency wala event sirf us currency wale asset ko rokta hai.
    Currency None (manual time) sab ko rokta hai."""
    cur = dt.hour * 60 + dt.minute
    for ev in news_events or []:
        h, m = ev[0], ev[1]
        currency = ev[2] if len(ev) > 2 else None
        nt = h * 60 + m
        diff = min(abs(cur - nt), 1440 - abs(cur - nt))
        if diff <= window_min:
            if not currency:
                return True
            if currency.upper() in asset.upper():
                return True
    return False


# ---------- 18. Payout Manual Note ----------
def payout_check(settings):
    """Return (ok, reason). payout_percent khali = sir ne set nahi kiya."""
    raw = str(settings.get("payout_percent", "")).strip()
    if raw == "":
        return True, "payout manual set nahi hai (sir settings mein likhe)"
    try:
        pct = float(raw)
    except Exception:
        return True, "payout value ghalat hai, check skip"
    pmin = _f(settings, "payout_min", 70)
    if pct < pmin:
        return False, f"payout manual {pct:g}% kam hai (min {pmin:g}%), skip note"
    return True, f"payout manual {pct:g}% theek hai"


# ---------- 19. Confidence Martingale Note ----------
def confidence_martingale_note(confidence, base_amount, steps):
    base = sc.martingale_note(base_amount, steps)
    if confidence >= 80:
        return base + " | confidence zyada hai"
    if confidence >= 70:
        return base + " | confidence theek hai"
    return base + " | WARNING confidence kam hai, ehtiyat karen"


# ---------- 20. Daily Amount Limit ----------
def daily_amount_used(rows, base_amount, today=None):
    if today is None:
        today = datetime.now().strftime("%Y-%m-%d")
    n = sum(1 for r in rows if r["date"] == today and r["result"] in ("WIN", "LOSS"))
    return n * float(base_amount), n


def daily_amount_check(rows, settings, base_amount):
    limit = _f(settings, "daily_amount_limit", 0)
    if limit <= 0:
        return True, "daily amount limit off hai"
    used, n = daily_amount_used(rows, base_amount)
    if used >= limit:
        return False, f"daily amount limit {limit:g} poori ho gayi ({n} results), stop note"
    return True, f"daily amount {used:g}/{limit:g} use hua hai"


# ---------- 21. Lagatar Loss Pause ----------
def loss_pause_check(rows, settings, now=None):
    """Return (paused, pause_until_or_None, reason)."""
    if now is None:
        now = datetime.now()
    need = _i(settings, "loss_pause_count", 2)
    mins = _i(settings, "loss_pause_minutes", 30)
    consec = sc.consecutive_losses(rows)
    if consec < need or not rows:
        return False, None, "loss pause nahi hai"
    last = rows[-1]
    try:
        last_dt = datetime.strptime(f"{last['date']} {last['time']}", "%Y-%m-%d %H:%M")
    except Exception:
        return False, None, "loss pause time parse nahi hua"
    until = last_dt + timedelta(minutes=mins)
    if now < until:
        return True, until, f"lagatar {consec} LOSS, pause {until.strftime('%H:%M')} tak hai"
    return False, until, "loss pause ka time guzar gaya"


# ---------- 22. Signal Countdown (beep + text) ----------
def countdown_beeps(signal_dt, now=None, test_mode=False, settings=None):
    """3-2-1 countdown beeps before signal if within 70s.
    Voice = beep + printed countdown (terminal mein TTS nahi hai)."""
    if settings is not None and str(settings.get("countdown", "on")).lower() == "off":
        return False
    if test_mode:
        print("  [TEST] Countdown check: 3...2...1 (beep callable hai)")
        return callable(sc.beep_signal)
    if now is None:
        now = datetime.now()
    wait = (signal_dt - now).total_seconds()
    if 0 <= wait <= 70:
        if wait > 3:
            time.sleep(wait - 3)
        for n in (3, 2, 1):
            print(f"  Countdown {n}... signal {signal_dt.strftime('%H:%M')}")
            sc.beep_signal()
            time.sleep(1)
        print(f"  *** SIGNAL TIME {signal_dt.strftime('%H:%M')} ***")
        return True
    return False


# ---------- 28. Auto Backup ----------
def auto_backup(base_dir, keep=5):
    base = Path(base_dir)
    data = base / "data"
    if not data.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest_root = base / "backup"
    dest = dest_root / stamp
    try:
        shutil.copytree(data, dest)
    except Exception:
        return None
    try:
        backups = sorted([p for p in dest_root.iterdir() if p.is_dir()])
        for old in backups[:-keep] if keep > 0 else []:
            shutil.rmtree(old, ignore_errors=True)
    except Exception:
        pass
    return dest


# ---------- 29. Last Settings ----------
LAST_KEYS = ["platform", "market", "market_full", "martingale", "martingale_full",
             "period", "period_days", "news", "news_enabled", "direction",
             "direction_full", "assets", "strategy", "strategy_full", "count"]


def save_last_settings(path, config):
    data = {k: config.get(k) for k in LAST_KEYS}
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
        return True
    except Exception:
        return False


def load_last_settings(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if all(k in data for k in ("platform", "assets", "count", "direction_full")):
            # Purani saved settings ke direction naam UP/DOWN mein badlo.
            for key in ("direction", "direction_full"):
                v = str(data.get(key) or "")
                v = v.replace("CALL Only", "UP Only").replace("PUT Only", "DOWN Only")
                data[key] = v
            return data
    except Exception:
        pass
    return None


# ---------- extra votes bundle (6,7,8,10) ----------
def extra_votes(candles):
    """Return (votes list, reasons list). Majority rule documented:
    final signal tabhi jab strategy+extra votes ki majority direction
    ke saath ho aur koi hard block na ho."""
    votes, reasons = [], []
    for fn in (macd_vote, bollinger_vote, stochastic_vote, candle_pattern_vote):
        v, r = fn(candles)
        votes.append(v)
        reasons.append(r)
    return votes, reasons


def votes_majority_ok(all_votes, direction):
    """True if majority of non-zero votes agree with direction."""
    nz = [v for v in all_votes if v != 0]
    if not nz:
        return True, 0, 0
    want = 1 if direction == "UP" else -1
    aligned = sum(1 for v in nz if v == want)
    return aligned * 2 > len(nz), aligned, len(nz)
