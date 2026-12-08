#!/usr/bin/env python3
"""
TAHIR TERMINAL - Same-to-Same Signal Bot (Pure Python, V5)
Video reference: Next-Gen Quotex AI Signal Bot (2026) - Trade with Tahir
https://youtu.be/aQi8sMyNgVU

Black terminal (Design A Gold Premium): 9 steps, arrow-key style menu,
gold progress, future timed UP/DOWN list, .txt export.
Signal labels sirf UP / DOWN hain.
V5: SETUP.bat one-click setup + chart/ folder se chart photo reading.
Bot khud Quotex par trade NAHI lagata. Insaan khud trade lagata hai.

Run:
  python tahir_terminal_bot.py               -> LIVE mode (Binance live data zaroori)
  python tahir_terminal_bot.py --test        -> TEST mode (fixed sample candles)
  python tahir_terminal_bot.py --test-up-only -> TEST: sirf UP signals
  python tahir_terminal_bot.py --test-down-only  -> TEST: sirf DOWN signals
  python tahir_terminal_bot.py --offline-check  -> LIVE data fail wala rasta check
  python tahir_terminal_bot.py --history 2026-12-05 -> us date ke results
  python tahir_terminal_bot.py --history-asset USD/DZD -> asset ke results

LIVE mode. Signal estimate hai. Profit ki koi guarantee nahi.
Koi paid API nahi. Binance free public data proxy analysis ke liye hai.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import chart_photo as cp
import future_checks as fc
import news_calendar_live as ncl
import reports as rp
import signal_checks as sc

BASE_DIR = Path(__file__).resolve().parent
ASSETS_FILE = BASE_DIR / "assets.txt"
NEWS_FILE = BASE_DIR / "data" / "news_times.txt"
NEWS_LOG_FILE = BASE_DIR / "data" / "news_log.csv"
RESULTS_FILE = BASE_DIR / "data" / "results.csv"
SETTINGS_FILE = BASE_DIR / "data" / "settings.txt"
SIGNALS_DIR = BASE_DIR / "signals"
CHART_DIR = BASE_DIR / "chart"
REPORTS_DIR = BASE_DIR / "reports"
LAST_SETTINGS_FILE = BASE_DIR / "data" / "last_settings.json"

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
ORANGE = "\033[33m"
CYAN = "\033[96m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
PURPLE = "\033[35m"
PINK = "\033[95m"
WHITE = "\033[97m"
GOLD = "\033[38;5;220m"  # Design A Gold Premium
GRAY = "\033[38;5;245m"
RAINBOW = [YELLOW, ORANGE, RED, PINK, PURPLE, CYAN]
TEST_FLAGS = ("--test", "--test-up-only", "--test-down-only",
              "--test-call-only", "--test-put-only")  # aakhri 2 purane hidden alias hain


def enable_windows_ansi():
    if os.name == "nt":
        try:
            os.system("")
        except Exception:
            pass


def clear():
    if any(f in sys.argv for f in TEST_FLAGS) or "--offline-check" in sys.argv:
        return
    os.system("cls" if os.name == "nt" else "clear")


def colorize_per_letter(text):
    out = []
    ci = 0
    for ch in text:
        if ch == " ":
            out.append(" ")
        else:
            out.append(f"{RAINBOW[ci % len(RAINBOW)]}{BOLD}{ch}{RESET}")
            ci += 1
    return "".join(out)


def banner(test_mode=False):
    # Design A Gold Premium: kala background, gold border, bara gold banner.
    w = 66
    print(f"{GOLD}  ┌{'─' * w}┐{RESET}")
    title = "T A H I R   B O T"
    pad = (w - len(title)) // 2
    print(f"{GOLD}  │{RESET}{' ' * pad}{GOLD}{BOLD}{title}{RESET}{' ' * (w - pad - len(title))}{GOLD}│{RESET}")
    sub = "PROFESSIONAL TRADING SYSTEM  v5.0.0"
    pad = (w - len(sub)) // 2
    print(f"{GOLD}  │{RESET}{' ' * pad}{GRAY}{sub}{RESET}{' ' * (w - pad - len(sub))}{GOLD}│{RESET}")
    print(f"{GOLD}  └{'─' * w}┘{RESET}")
    now = datetime.now()
    print(f"{GOLD}  Premium Trading Terminal{RESET}")
    print(f"{WHITE}  TAHIR1 (LT0003){RESET}")
    print(f"{GOLD}  {now.strftime('%m/%d/%Y, %I:%M:%S %p')}{RESET}")
    mode_line = "TEST MODE: sample data, live signal nahi." if test_mode else "LIVE mode. Signal estimate hai."
    mode_color = YELLOW if test_mode else GREEN
    print(f"{mode_color}  {mode_line}{RESET}")
    print(f"{GOLD}  {'─' * w}{RESET}")


def step_header(n, title):
    print()
    box_w = 62
    print(f"{GOLD}  ┌{'─' * box_w}┐{RESET}")
    label = f"STEP {n}/9: {title}"
    pad = box_w - len(label) - 2
    left = pad // 2
    right = pad - left
    print(f"{GOLD}  │{RESET}{' ' * left}{WHITE}{BOLD}{label}{RESET}{' ' * right}{GOLD}│{RESET}")
    print(f"{GOLD}  └{'─' * box_w}┘{RESET}")


def tick_line(text):
    print(f"{GREEN}  ✓ {text}{RESET}")


def choose(title, options, default_idx=0, test_mode=False):
    if test_mode:
        print(f"{GREEN}  {title}{RESET}")
        for i, opt in enumerate(options):
            mark = f"{CYAN}>{RESET}" if i == default_idx else " "
            print(f"  {mark} {opt}")
        print(f"{YELLOW}  [TEST auto-select: {options[default_idx]}]{RESET}")
        return options[default_idx]
    try:
        if sys.stdin.isatty() and sys.stdout.isatty():
            import questionary
            ans = questionary.select(
                title, choices=options, default=options[default_idx],
                instruction="(Use arrow keys)",
            ).ask()
            if ans is not None:
                return ans
    except Exception:
        pass
    print(f"{GREEN}  {title} (Use arrow keys / number likhen){RESET}")
    for i, opt in enumerate(options, 1):
        mark = f"{CYAN}>{RESET}" if i - 1 == default_idx else " "
        print(f"  {mark} {i}. {opt}")
    while True:
        try:
            raw = input(f"  Number likhen (1-{len(options)}) aur Enter dabayen [default {default_idx + 1}]: ").strip()
            if raw == "":
                return options[default_idx]
            idx = int(raw) - 1
            if 0 <= idx < len(options):
                return options[idx]
        except (ValueError, EOFError, KeyboardInterrupt):
            if isinstance(sys.exc_info()[1], KeyboardInterrupt):
                raise
            pass
        print(f"{RED}  Ghalat number hai, dobara likhen.{RESET}")


def choose_assets(assets, default_asset, test_mode=False):
    if test_mode:
        print(f"{GREEN}  SELECT OTC ASSETS (spacebar to select):{RESET}")
        for a in assets[:17]:
            mark = f"{CYAN}>{RESET}" if a == default_asset else " "
            check = "●" if a == default_asset else "○"
            print(f"  {mark} {check} {a}")
        print(f"  {WHITE}(Move up and down to reveal more choices){RESET}")
        print(f"{YELLOW}  [TEST auto-select: {default_asset}]{RESET}")
        return [default_asset]
    try:
        if sys.stdin.isatty() and sys.stdout.isatty():
            import questionary
            ans = questionary.checkbox(
                "SELECT OTC ASSETS (spacebar to select):",
                choices=assets,
                instruction="(Press <space> to select, <a> to toggle all, <i> to invert selection, and <enter> to proceed)",
            ).ask()
            if ans:
                return ans
            if ans == []:
                print(f"{YELLOW}  Koi asset select nahi hua, default {default_asset} liya gaya.{RESET}")
                return [default_asset]
    except Exception:
        pass
    print(f"{GREEN}  SELECT OTC ASSETS (spacebar to select):{RESET}")
    print("  (Press <space> to select, <a> to toggle all, <i> to invert selection, and <enter> to proceed)")
    for i, a in enumerate(assets, 1):
        mark = f"{CYAN}>{RESET}" if a == default_asset else " "
        print(f"  {mark} {i}. {a}")
    print("  Ek ya zyada number comma se likhen, jaise 2 ya 2,5. Khali Enter = default.")
    raw = input(f"  Number likhen [default: {default_asset}]: ").strip()
    if raw == "":
        return [default_asset]
    if raw.lower() == "a":
        return list(assets)
    selected = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            idx = int(part) - 1
            if 0 <= idx < len(assets):
                selected.append(assets[idx])
    return selected or [default_asset]


def progress(label, seconds=0.5):
    # V3 Design 2 fix: ek saaf line, koi overlap wala bar nahi.
    print(f"{GREEN}  {label} [####################] 100%{RESET}")
    time.sleep(min(seconds, 0.3))


def ask_yn(prompt, default_yes=True, test_mode=False):
    if test_mode:
        print(f"{YELLOW}  [TEST] {prompt} {'Y' if default_yes else 'n'}{RESET}")
        return default_yes
    suffix = "(Y/n)" if default_yes else "(y/n)"
    try:
        ans = input(f"  {prompt} {suffix}: ").strip().lower()
    except EOFError:
        return default_yes
    if ans == "":
        return default_yes
    return ans in ("y", "yes")


# ---------- Technical Analysis (pure python) ----------
def ema(prices, period):
    return sc.ema(prices, period)


def rsi(prices, period=14):
    if len(prices) < period + 1:
        return 50.0
    gains, losses = [], []
    for i in range(1, len(prices)):
        d = prices[i] - prices[i - 1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def momentum_vote(prices, lookback=5):
    if len(prices) <= lookback:
        return 0
    diff = prices[-1] - prices[-1 - lookback]
    return 1 if diff > 0 else (-1 if diff < 0 else 0)


def ema_vote(prices):
    e9, e21 = ema(prices, 9), ema(prices, 21)
    return (1 if e9 > e21 else -1), e9, e21


def rsi_vote(prices):
    r = rsi(prices, 14)
    if r < 30:
        return 1, r
    if r > 70:
        return -1, r
    return (1 if r > 50 else -1), r


def analyze(prices, strategy):
    """Hamari strategy definitions (video ke andar ka formula NAHI hai):
    1st=EMA trend, 2nd=RSI, 3rd=Momentum, 4th=EMA+RSI, Adaptive=majority."""
    ev, e9, e21 = ema_vote(prices)
    rv, r = rsi_vote(prices)
    mv = momentum_vote(prices)
    reasons = []
    if strategy.startswith("1st"):
        score = ev
        reasons.append(f"EMA9 {e9:.2f} vs EMA21 {e21:.2f} -> {'UP' if ev > 0 else 'DOWN'}")
        votes = [ev]
    elif strategy.startswith("2nd"):
        score = rv
        reasons.append(f"RSI {r:.1f} -> {'UP' if rv > 0 else 'DOWN'}")
        votes = [rv]
    elif strategy.startswith("3rd"):
        score = mv if mv != 0 else ev
        reasons.append(f"Momentum last 5 candles -> {'UP' if score > 0 else 'DOWN'}")
        votes = [score]
    elif strategy.startswith("4th"):
        score = ev + rv
        if score == 0:
            score = ev
        reasons.append(f"EMA vote {ev:+d}, RSI vote {rv:+d} (RSI {r:.1f})")
        votes = [ev, rv]
    else:
        score = ev + rv + mv
        if score == 0:
            score = ev
        reasons.append(f"EMA vote {ev:+d} (EMA9 {e9:.2f} / EMA21 {e21:.2f})")
        reasons.append(f"RSI vote {rv:+d} (RSI {r:.1f})")
        reasons.append(f"Momentum vote {mv:+d}")
        reasons.append("Adaptive = teeno votes ki majority")
        votes = [ev, rv, mv]
    direction = "UP" if score >= 0 else "DOWN"
    aligned = sum(1 for v in votes if (v > 0) == (direction == "UP"))
    return direction, score, reasons, r, aligned, len(votes)


# ---------- Live data (Binance free public) ----------
def fetch_live_candles(interval="1m", limit=300):
    if os.environ.get("TAHIR_FORCE_OFFLINE") == "1":
        return None
    url = f"https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval={interval}&limit={limit}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        candles = []
        for c in data:
            candles.append({
                "open": float(c[1]), "high": float(c[2]),
                "low": float(c[3]), "close": float(c[4]),
            })
        if len(candles) >= 30:
            return candles
    except Exception:
        pass
    return None


def fetch_live_bundle(period_days):
    limit_1m = min(1000, max(300, period_days * 100))
    candles_1m = fetch_live_candles("1m", limit_1m)
    if not candles_1m:
        return None, None, None, None
    candles_5m = fetch_live_candles("5m", 300)
    if not candles_5m:
        candles_5m = sc.aggregate_candles(candles_1m, 5)
    candles_15m = fetch_live_candles("15m", 200)
    if not candles_15m:
        candles_15m = sc.aggregate_candles(candles_1m, 15)
    source = f"Binance BTCUSDT live 1m x{len(candles_1m)} + 5m x{len(candles_5m)} + 15m x{len(candles_15m)} (free public, proxy data)"
    return candles_1m, candles_5m, candles_15m, source


def sample_candles(n=300, start=100.0):
    """TEST mode ke liye fixed sample candles. Ye live signal nahi hain."""
    candles = []
    price = start
    for i in range(n):
        drift = 0.08
        wave = 0.25 if (i % 7) < 4 else -0.15
        open_p = price
        close_p = price + drift + wave
        high_p = max(open_p, close_p) + 0.12
        low_p = min(open_p, close_p) - 0.12
        candles.append({"open": open_p, "high": high_p, "low": low_p, "close": close_p})
        price = close_p
    return candles


def load_assets():
    assets = []
    try:
        for line in ASSETS_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                assets.append(line)
    except Exception:
        pass
    return assets or ["USD/DZD (OTC)"]


# ---------- Signals (20 checks backend mein) ----------
def generate_signals(config, candles_1m, candles_5m, test_mode=False, candles_15m=None, settings=None):
    if settings is None:
        settings = fc.load_settings(SETTINGS_FILE)
    if candles_15m is None:
        candles_15m = sc.aggregate_candles(candles_1m, 15)
    prices = sc.closes(candles_1m)
    base_direction, score, reasons, rsi_value, aligned, total_votes = analyze(prices, config["strategy_full"])
    mode = sc.direction_mode(config["direction_full"])
    rows = sc.read_results(RESULTS_FILE)
    consec = sc.consecutive_losses(rows)
    candle_ok, candle_ratio, candle_reason = sc.candle_size_check(candles_1m)
    tf_agree, d1, d5 = sc.timeframe_agreement(candles_1m, candles_5m)
    flat = sc.is_flat_asset(candles_1m)
    # News active tracking (V3): live calendar har generation par.
    include_medium = str(settings.get("news_medium", "off")).lower() == "on"
    if config.get("news_events_override") is not None:
        news_events = config["news_events_override"]
        news_times = sorted({(e[0], e[1]) for e in news_events})
        news_source = config.get("news_source", "File")
        news_status = config.get("news_status", "")
    elif config["news_enabled"] and not test_mode:
        news_events, news_source, news_status = ncl.get_live_news_events(
            NEWS_FILE, include_medium=include_medium)
        news_times = sorted({(e[0], e[1]) for e in news_events})
    else:
        news_events = ncl.merged_events(NEWS_FILE)
        news_times = sorted({(e[0], e[1]) for e in news_events})
        news_source, news_status = "File", ""
    # V5 chart photo: sirf extra vote, Binance data primary hai.
    chart_on = str(settings.get("chart_photo", "on")).lower() == "on"
    if config.get("chart_result") is not None or config.get("chart_note"):
        chart_result = config.get("chart_result")
        chart_note = config.get("chart_note", "")
    elif chart_on:
        chart_result, chart_note = cp.read_chart(CHART_DIR)
    else:
        chart_result, chart_note = None, "Chart photo off hai (settings), data se signal hai"
    chart_dir_vote = cp.chart_vote(chart_result)
    times = sc.make_future_times(config["count"])
    signals = []
    for i, t in enumerate(times):
        asset = config["assets"][i % len(config["assets"])]
        # V3 Both fix: har slot apni window par re-analyze hota hai.
        window = sc.slot_window(candles_1m, i, len(times))
        slot_dir, slot_score, slot_reasons, slot_rsi, slot_aligned, slot_total = analyze(
            sc.closes(window), config["strategy_full"])
        direction = mode if mode in ("UP", "DOWN") else slot_dir
        s_candle_ok, s_ratio, s_candle_reason = sc.candle_size_check(window)
        s_tf_agree, s_d1, s_d5 = sc.timeframe_agreement(window, sc.aggregate_candles(window, 5))
        s_flat = sc.is_flat_asset(window)
        wick_blocked, wick_reason = sc.wick_rejection_check(window, direction)
        conf = sc.confidence_score(slot_aligned, slot_total, s_candle_ok, wick_blocked, s_tf_agree, s_flat, consec)
        # ---- V4 future checks (per-slot) ----
        s15 = sc.aggregate_candles(window, 15)
        tf3_ok, _d1x, _d5x, _d15x = fc.three_timeframe_agreement(window, sc.aggregate_candles(window, 5), s15)
        sess_ok, sess_reason = fc.session_check(t, settings, test_mode=test_mode)
        vol_ok, vol_val, vol_reason = fc.volatility_check(window, settings)
        trend_ok, trend_val, trend_reason = fc.trend_strength_check(window, settings)
        sr_ok, sr_reason = fc.sr_check(window, direction)
        bo_ok, bo_reason = fc.breakout_check(window, direction)
        if bo_ok:
            sr_ok = True  # breakout S/R block ko confirm karta hai
        div_ok, div_reason = fc.rsi_divergence_check(window)
        xvotes, xreasons = fc.extra_votes(window)
        maj_ok, maj_aligned, maj_total = fc.votes_majority_ok(xvotes, direction)
        if maj_total and maj_aligned * 2 > maj_total:
            conf = min(100, conf + 5)
        elif maj_total and maj_aligned * 2 < maj_total:
            conf = max(0, conf - 15)
        cross_ok, cross_reason = fc.ema_fresh_cross(window)
        if cross_ok:
            conf = min(100, conf + 5)
        # V5 chart photo vote: agree +3 (max 99), disagree -5, hard-block kabhi nahi.
        chart_reason = ""
        if chart_dir_vote in ("UP", "DOWN"):
            if chart_dir_vote == direction:
                conf = min(99, conf + 3)
                chart_reason = "chart photo agree (+3)"
            else:
                conf = max(0, conf - 5)
                chart_reason = "chart photo disagree (-5)"
        pair_ok, pair_reason = fc.pair_opposite_check(config["assets"], window, sc.aggregate_candles(window, 5))
        worst_skip, worst_reason = fc.worst_asset_skip(rows, asset)
        payout_ok, payout_reason = fc.payout_check(settings)
        wait_reasons = []
        if not sess_ok:
            wait_reasons.append(sess_reason)
        if not vol_ok:
            wait_reasons.append(vol_reason)
        if not trend_ok:
            wait_reasons.append(trend_reason)
        if not sr_ok:
            wait_reasons.append(sr_reason)
        if not div_ok:
            wait_reasons.append(div_reason)
        if not tf3_ok:
            wait_reasons.append("teen timeframe (1m/5m/15m) alag hain")
        if not maj_ok:
            wait_reasons.append("extra votes (MACD/Bollinger/Stochastic/Pattern) majority against hai")
        if not pair_ok:
            wait_reasons.append(pair_reason)
        if worst_skip:
            wait_reasons.append(worst_reason)
        if consec >= 2:
            wait_reasons.append(f"lagatar {consec} LOSS, naya signal WAIT")
        if s_flat:
            wait_reasons.append("asset movement flat hai")
        if not s_candle_ok:
            wait_reasons.append(s_candle_reason)
        if wick_blocked:
            wait_reasons.append(wick_reason)
        if not s_tf_agree:
            wait_reasons.append(f"1m {s_d1} aur 5m {s_d5} alag hain")
        if conf < 70:
            wait_reasons.append(f"confidence {conf} kam hai (70 se neeche)")
        news_blocked = config["news_enabled"] and fc.news_blocked_for_asset(t, news_events, asset)
        expiry = sc.signal_expiry(t)
        if news_blocked:
            final_dir = "SKIP (NEWS)"
            sc.log_news_block(NEWS_LOG_FILE, t, asset, news_times)
        elif not payout_ok:
            final_dir = "SKIP (PAYOUT)"
        elif wait_reasons:
            final_dir = "WAIT"
        else:
            final_dir = direction
        sig = {
            "no": i + 1, "dt": t, "time": t.strftime("%H:%M"),
            "asset": asset, "direction": final_dir,
            "locked_direction": direction, "confidence": conf,
            "expiry_dt": expiry, "expiry": expiry.strftime("%H:%M:%S"),
            "trend_reason": f"slot trend {slot_dir} score {slot_score}",
            "candle_reason": s_candle_reason,
            "news_reason": "news block hai" if news_blocked else "news clear hai",
            "future_reason": f"{vol_reason}; {trend_reason}; {bo_reason}; {cross_reason}",
            "votes_reason": "; ".join(xreasons),
            "wait_reason": "; ".join(wait_reasons),
            "chart_reason": chart_reason,
        }
        sig["wajah"] = sc.wajah_line(sig)
        signals.append(sig)
    signals = sc.dedupe_signals(signals)
    signals = sc.final_strong_lock(signals, config["count"])
    meta = {
        "base_direction": base_direction, "score": score, "reasons": reasons,
        "rsi": rsi_value, "consec_loss": consec, "candle_ok": candle_ok,
        "tf_agree": tf_agree, "d1": d1, "d5": d5, "flat": flat,
        "news_times": news_times, "news_events": news_events,
        "best3": fc.best3_assets(config["assets"], candles_1m, rows),
        "news_source": news_source,
        "news_status": news_status, "direction_mode": mode,
        "chart_line": chart_note, "chart_vote": chart_dir_vote,
    }
    return signals, meta


def export_signals(signals, config, meta, source, past_check, base_amount, test_mode=False):
    SIGNALS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    fname = f"Signals_{stamp}.txt"
    path = SIGNALS_DIR / fname
    mtg_steps = config["martingale"].split()[0]
    lines = []
    lines.append("TAHIR TERMINAL - Generated Signals")
    lines.append("TEST MODE: fixed sample data; not live signals." if test_mode
                 else "LIVE mode. Signal estimate hai.")
    lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Platform: {config['platform']} | Market: {config['market']}")
    lines.append(f"Assets: {', '.join(config['assets'])}")
    lines.append(f"Strategy: {config['strategy']} | Martingale: {config['martingale']} | Period: {config['period']}")
    lines.append(f"News Filter: {config['news']} | Direction: {config['direction']}")
    lines.append(f"News Source: {meta.get('news_source', 'File')}")
    lines.append(f"Chart Photo: {meta.get('chart_line', 'Chart photo nahi mili, data se signal hai')}")
    lines.append(f"Data: {source}")
    lines.append(f"Analysis Score: {meta['score']} (RSI {meta['rsi']:.1f})")
    lines.append(f"Past check: {past_check['note']}")
    lines.append(sc.martingale_note(base_amount, mtg_steps))
    lines.append("")
    for s in signals:
        if s["direction"] == "UP":
            d = "UP"
        elif s["direction"] == "DOWN":
            d = "DOWN"
        else:
            d = s["direction"]
        lines.append(f"{s['no']:02d}. {s['time']} | {s['asset']} | {d} | Confidence {s['confidence']} | Valid till {s['expiry']}")
        lines.append(f"    {s['wajah']}")
        lines.append(f"    {fc.confidence_martingale_note(s['confidence'], base_amount, mtg_steps)}")
        if s.get("future_reason"):
            lines.append(f"    Checks: {s['future_reason']}")
        if s.get("chart_reason"):
            lines.append(f"    Chart: {s['chart_reason']}")
    lines.append("")
    lines.append("Note: Trade signal time se 1 second pehle place karen.")
    lines.append("Bot khud trade nahi lagata. Signal estimate hai, profit ki guarantee nahi.")
    text = "\n".join(lines) + "\n"
    path.write_text(text, encoding="utf-8")
    root_copy = BASE_DIR / fname
    root_copy.write_text(text, encoding="utf-8")
    return path, root_copy


def record_results(signals, test_mode=False):
    if test_mode:
        return
    signals = sc.mark_expired(signals)
    if not ask_yn("Record WIN/LOSS results now?", default_yes=False, test_mode=False):
        return
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    new_file = not RESULTS_FILE.exists()
    # purani 5-column file ho to header upgrade check
    rows_existing = []
    if RESULTS_FILE.exists():
        rows_existing = RESULTS_FILE.read_text(encoding="utf-8").splitlines()
    with RESULTS_FILE.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file or not rows_existing:
            w.writerow(["date", "time", "asset", "direction", "result", "wajah"])
        today = datetime.now().strftime("%Y-%m-%d")
        for s in signals:
            if s["direction"] not in ("UP", "DOWN"):
                continue
            try:
                ans = input(f"  {s['no']:02d}. {s['time']} {s['asset']} {s['direction']} - WIN/LOSS/SKIP [SKIP]: ").strip().upper()
            except EOFError:
                break
            if ans in ("WIN", "W"):
                result, wajah = "WIN", ""
            elif ans in ("LOSS", "L", "LOSE"):
                result = "LOSS"
                try:
                    wajah = input("    Loss ki wajah likhen (news/late/opposite/other): ").strip().lower() or "other"
                except EOFError:
                    wajah = "other"
            else:
                continue
            w.writerow([today, s["time"], s["asset"], s["direction"], result, wajah])
    print(f"{GREEN}  Results saved to data/results.csv{RESET}")


# ---------- Main flow ----------
def run_once(test_mode=False, forced_direction=None):
    settings = fc.load_settings(SETTINGS_FILE)
    backup_dir = fc.auto_backup(BASE_DIR, keep=fc._i(settings, "backup_keep", 5))
    banner(test_mode=test_mode)
    if backup_dir and not test_mode:
        print(f"{CYAN}  Auto backup: backup/{backup_dir.name}{RESET}")
    use_last = False
    last_config = None
    if not test_mode:
        last_config = fc.load_last_settings(LAST_SETTINGS_FILE)
        if last_config and ask_yn("Last settings use karen?", default_yes=False, test_mode=False):
            use_last = True
            print(f"{GREEN}  Last settings use ho rahi hain.{RESET}")
    if test_mode:
        print(f"{YELLOW}  TEST MODE: Fixed sample candles use honge. Ye live signals nahi hain.{RESET}")
    else:
        print(f"{GREEN}  LIVE mode. Signal estimate hai.{RESET}")

    if use_last:
        platform = last_config["platform"]
        market_full = last_config["market_full"]
        market_short = last_config["market"]
        martingale_full = last_config["martingale_full"]
        mtg_num = last_config["martingale"].split()[0]
        period_full = f"{last_config['period_days']} Days"
        period_days = int(last_config["period_days"])
        news_enabled = bool(last_config["news_enabled"])
        direction_full = last_config["direction_full"]
        direction_short = last_config["direction"]
        selected_assets = list(last_config["assets"])
        strategy_full = last_config["strategy_full"]
        strategy_short = last_config["strategy"]
        count = int(last_config["count"])
    if not use_last:
        step_header(1, "PLATFORM SELECTION")
        tick_line("Platforms loaded successfully")
        platform = choose("SELECT TRADING PLATFORM:", ["Quotex", "Pocket Option", "Binomo", "Other Platforms"], 0, test_mode)
        print(f"{GREEN}  Platform Selected: {platform}{RESET}")

        step_header(2, "MARKET TYPE SELECTION")
        tick_line("Market analysis complete")
        market_full = choose("SELECT MARKET TYPE:", [
            "Real Market - Live trading conditions",
            "OTC Market - Over-the-counter trading",
            "Both Markets - Maximum opportunities",
        ], 1, test_mode)
        market_short = "OTC" if market_full.startswith("OTC") else ("Real" if market_full.startswith("Real") else "Both")
        print(f"{GREEN}  Market Type Selected: {market_short}{RESET}")

        step_header(3, "RISK MANAGEMENT SETUP")
        tick_line("Risk parameters optimized")
        martingale_full = choose("SELECT MARTINGALE STEPS:", [
            "1 Steps Martingale - Conservative approach",
            "2 Steps Martingale - Balanced strategy",
            "3 Steps Martingale - Moderate risk",
            "4 Steps Martingale - Aggressive approach",
            "5 Steps Martingale - Maximum risk",
        ], 0, test_mode)
        mtg_num = martingale_full.split()[0]
        print(f"{GREEN}  Martingale Steps: {mtg_num} Step{RESET}")

        step_header(4, "TECHNICAL ANALYSIS PERIOD")
        tick_line("Analysis algorithms ready")
        period_full = choose("SELECT ANALYSIS PERIOD:", [
            "2 Days - Short-term trends", "3 Days - Quick analysis",
            "5 Days - Standard period", "7 Days - Weekly analysis",
            "14 Days - Extended analysis",
        ], 4, test_mode)
        period_days = int(period_full.split()[0])
        print(f"{GREEN}  Analysis Period: {period_days} Days{RESET}")

        step_header(5, "NEWS FILTER CONFIGURATION")
        tick_line("News feeds synchronized")
        news_full = choose("CONFIGURE NEWS FILTER:", [
            "Enable - Filter high-impact news", "Disable - Trade through all conditions",
        ], 0, test_mode)
        news_enabled = news_full.startswith("Enable")
        print(f"{GREEN}  News Filter: {'Enabled' if news_enabled else 'Disabled'}{RESET}")
        if news_enabled:
            print(f"{GREEN}  News active tracking: ON (Live Calendar + File){RESET}")

        step_header(6, "TRADING DIRECTION PREFERENCE")
        tick_line("Market sentiment analyzed")
        direction_options = [
            "UP Only",
            "DOWN Only",
            "Both Directions",
        ]
        if forced_direction == "UP":
            direction_full = direction_options[0]
            print(f"{GREEN}  SELECT TRADING DIRECTION:{RESET}")
            print(f"{YELLOW}  [TEST auto-select: {direction_full}]{RESET}")
        elif forced_direction == "DOWN":
            direction_full = direction_options[1]
            print(f"{GREEN}  SELECT TRADING DIRECTION:{RESET}")
            print(f"{YELLOW}  [TEST auto-select: {direction_full}]{RESET}")
        else:
            direction_full = choose("SELECT TRADING DIRECTION:", direction_options, 2, test_mode)
        direction_short = "UP Only" if direction_full.startswith("UP") else ("DOWN Only" if direction_full.startswith("DOWN") else "Both")
        print(f"{GREEN}  Trading Direction: {direction_short}{RESET}")

        step_header(7, "ASSET SELECTION")
        assets = load_assets()
        default_asset = "USD/DZD (OTC)" if "USD/DZD (OTC)" in assets else assets[0]
        print(f"{GREEN}  Found 77 available assets{RESET}")
        print(f"{CYAN}  (Editable list loaded: {len(assets)} assets from assets.txt - video ki poori 77 list screen par nahi dikhayi gayi thi){RESET}")
        selected_assets = choose_assets(assets, default_asset, test_mode)
        print(f"{GREEN}  Assets Selected: {len(selected_assets)} assets{RESET}")
        for a in selected_assets:
            print(f"{GREEN}    - {a}{RESET}")

        step_header(8, "TRADING STRATEGY SELECTION")
        tick_line("Trading algorithms optimized")
        strategy_full = choose("SELECT TRADING STRATEGY:", [
            "1st Strategy", "2nd Strategy", "3rd Strategy", "4th Strategy",
            "Adaptive Strategy - AI powered",
        ], 4, test_mode)
        strategy_short = "Adaptive Strategy" if strategy_full.startswith("Adaptive") else strategy_full
        print(f"{GREEN}  Strategy Selected: {strategy_short}{RESET}")

        step_header(9, "SIGNAL GENERATION VOLUME")
        tick_line("Signal parameters calculated")
        count_full = choose("SELECT SIGNAL COUNT:", [
            "10 Signals - Quick session", "25 Signals - Standard session",
            "50 Signals - Extended session", "100 Signals - Marathon session",
        ], 0, test_mode)
        count = int(count_full.split()[0])
        print(f"{GREEN}  Signal Count: {count} signals{RESET}")

    config = {
        "platform": platform, "market": market_short, "market_full": market_full,
        "martingale": f"{mtg_num} Step", "martingale_full": martingale_full,
        "period": f"{period_days} Days", "period_days": period_days,
        "news": "Enabled" if news_enabled else "Disabled", "news_enabled": news_enabled,
        "direction": direction_short, "direction_full": direction_full,
        "assets": selected_assets, "strategy": strategy_short,
        "strategy_full": strategy_full, "count": count,
    }

    rows = sc.read_results(RESULTS_FILE)
    # V3 live news: har generation par calendar check (LIVE mode mein).
    include_medium = str(settings.get("news_medium", "off")).lower() == "on"
    if news_enabled and not test_mode:
        news_events_now, news_source, news_status = ncl.get_live_news_events(
            NEWS_FILE, include_medium=include_medium)
        news_times_now = sorted({(e[0], e[1]) for e in news_events_now})
    else:
        news_events_now = ncl.merged_events(NEWS_FILE)
        news_times_now = sorted({(e[0], e[1]) for e in news_events_now})
        news_source, news_status = "File", ""
    config["news_times_override"] = news_times_now
    config["news_events_override"] = news_events_now
    config["news_source"] = news_source
    config["news_status"] = news_status
    # V5 chart photo: chart/ folder ki newest screenshot (extra vote only).
    if str(settings.get("chart_photo", "on")).lower() == "on":
        chart_result_now, chart_note_now = cp.read_chart(CHART_DIR)
    else:
        chart_result_now, chart_note_now = None, "Chart photo off hai (settings), data se signal hai"
    config["chart_result"] = chart_result_now
    config["chart_note"] = chart_note_now
    fc.save_last_settings(LAST_SETTINGS_FILE, config)
    nxt, mins_left = sc.next_news(datetime.now(), news_times_now) if news_enabled else (None, None)
    warn_time, warn_text = sc.best_time_warning(rows)
    report = sc.asset_win_report(rows)
    wajah_warn = sc.loss_wajah_warning(rows)

    print()
    print(f"{GOLD}  {'─' * 62}{RESET}")
    print(f"{WHITE}{BOLD}  TRADING CONFIGURATION SUMMARY{RESET}")
    print(f"{GOLD}  {'─' * 62}{RESET}")
    print(f"  Platform: {config['platform']}")
    print(f"  Market Type: {config['market']}")
    print(f"  Martingale Steps: {config['martingale']}")
    print(f"  Analysis Period: {config['period']}")
    print(f"  News Filter: {config['news']}")
    if news_enabled:
        if news_status:
            print(f"{YELLOW}  {news_status}{RESET}")
        if nxt:
            print(f"  Next News: {nxt.strftime('%H:%M')} PKT ({mins_left} min baaki) - {news_source}")
        else:
            print(f"  Next News: koi time file mein nahi hai - {news_source}")
    print(f"  Direction: {config['direction']}")
    print(f"  Assets Selected: {len(selected_assets)} assets")
    print(f"  Strategy: {config['strategy']}")
    print(f"  Signal Count: {config['count']}")
    if warn_text:
        print(f"{YELLOW}  Time check: {warn_text}{RESET}")
    if wajah_warn:
        print(f"{YELLOW}  Loss wajah warning: '{wajah_warn}' dobara hui hai, pehle check karen.{RESET}")
    for a, s in report.items():
        flag = f"  {s['flag']}" if s["flag"] else ""
        print(f"{CYAN}  Asset report {a}: win {s['win_pct']}% ({s['total']} results){flag}{RESET}")
    sess_ok_now, sess_reason_now = fc.session_check(datetime.now(), settings, test_mode=test_mode)
    print(f"{CYAN}  Session: {sess_reason_now}{RESET}")
    payout_ok_now, payout_reason_now = fc.payout_check(settings)
    print(f"{CYAN}  Payout: {payout_reason_now}{RESET}")
    print(f"{CYAN}  News Medium: {settings.get('news_medium', 'off')}{RESET}")
    print(f"{GOLD}  Chart Photo: {chart_note_now}{RESET}")
    print()

    if sc.stop_rule(rows):
        print(f"{RED}{BOLD}  Aaj band - 3 loss ho gaye{RESET}")
        print(f"{YELLOW}  Aaj ke 3 LOSS record mein hain. Signal rok diya gaya.{RESET}")
        return 3

    _base_amt = fc._f(settings, "base_amount", 1)
    amt_ok, amt_reason = fc.daily_amount_check(rows, settings, _base_amt)
    if not amt_ok:
        print(f"{RED}{BOLD}  {amt_reason}{RESET}")
        return 3
    paused, pause_until, pause_reason = fc.loss_pause_check(rows, settings)
    if paused:
        print(f"{RED}{BOLD}  {pause_reason}{RESET}")
        print(f"{YELLOW}  Pause ke baad dobara chalayen. Signal rok diya gaya.{RESET}")
        return 3

    if not ask_yn("START SIGNAL GENERATION?", default_yes=True, test_mode=test_mode):
        print(f"{YELLOW}  Cancel kar diya gaya.{RESET}")
        return 0

    print()
    print(f"{WHITE}{BOLD}  INITIATING SIGNAL GENERATION SEQUENCE{RESET}")
    print("  Processing signal generation...")
    progress("Initializing Trading Engine", 0.5)

    if test_mode:
        candles_1m = sample_candles()
        candles_5m = sc.aggregate_candles(candles_1m, 5)
        candles_15m = sc.aggregate_candles(candles_1m, 15)
        source = "TEST sample candles (live nahi hai)"
        print(f"{YELLOW}  TEST sample candles use ho rahi hain.{RESET}")
    else:
        candles_1m, candles_5m, candles_15m, source = fetch_live_bundle(period_days)
        if not candles_1m:
            print(f"{RED}{BOLD}  Live data nahi mila, signal rok diya{RESET}")
            print(f"{YELLOW}  Internet check karke dobara chalayen. Fake signal nahi banaya gaya.{RESET}")
            return 2
        print(f"{GREEN}  Live data mila: {source}{RESET}")

    progress("Fetching Real-Time Market Data", 0.6)
    progress("Performing Technical Analysis", 0.6)
    past_check = sc.past_data_check(candles_1m)
    print(f"{CYAN}  Past check: {past_check['note']}{RESET}")
    progress("Applying AI Prediction Models", 0.6)
    progress("Generating Trading Signals", 0.6)
    print(f"{GREEN}  Finalizing signal calculations...{RESET}")

    signals, meta = generate_signals(config, candles_1m, candles_5m, test_mode=test_mode, candles_15m=candles_15m, settings=settings)
    print(f"{CYAN}  Analysis: RSI={meta['rsi']:.1f}  Score={meta['score']}  Base={meta['base_direction']}{RESET}")
    for rs in meta["reasons"]:
        print(f"{CYAN}    - {rs}{RESET}")
    print(f"{CYAN}  Timeframe: 1m {meta['d1']} / 5m {meta['d5']}  Agree={meta['tf_agree']}{RESET}")
    _tf3, _x1, _x5, _x15 = fc.three_timeframe_agreement(candles_1m, candles_5m, candles_15m)
    print(f"{CYAN}  Teen Timeframe: 1m {_x1} / 5m {_x5} / 15m {_x15}  Agree={_tf3}{RESET}")
    if meta.get("best3"):
        print(f"{CYAN}  Best 3 Asset: {', '.join(a for a, _s, _n in meta['best3'])}{RESET}")
    base_amount = sc.load_base_amount(SETTINGS_FILE)
    print(f"{CYAN}  {sc.martingale_note(base_amount, mtg_num)}{RESET}")

    print()
    print(f"{WHITE}{BOLD}  GENERATED TRADING SIGNALS{RESET}")
    print(f"{GOLD}  {'─' * 62}{RESET}")
    # V5 Design A Gold Premium: gold border wali signal rows,
    # number + time, UP hara / DOWN laal, pair, gold Conf.
    card_w = 64
    chart_short = meta.get("chart_line", "")
    if len(chart_short) > card_w - 16:
        chart_short = chart_short[: card_w - 19] + "..."
    for s in signals:
        if s["direction"] == "UP":
            col, label = GREEN, "UP"
        elif s["direction"] == "DOWN":
            col, label = RED, "DOWN"
        else:
            col, label = YELLOW, s["direction"]
        wajah_short = s["wajah"]
        if len(wajah_short) > card_w - 4:
            wajah_short = wajah_short[: card_w - 7] + "..."
        print(f"  {GOLD}+{'-' * card_w}+{RESET}")
        print(f"  {GOLD}|{RESET} {s['no']:02d}. {BOLD}{s['time']}{RESET}  {col}{BOLD}{label}{RESET}  {s['asset']}  {GOLD}Conf {s['confidence']}{RESET}")
        print(f"  {GOLD}|{RESET} Valid till {s['expiry']} | {s['news_reason']}")
        print(f"  {GOLD}|{RESET} {CYAN}{wajah_short}{RESET}")
        if chart_short:
            print(f"  {GOLD}|{RESET} Chart Photo: {chart_short}")
        print(f"  {GOLD}+{'-' * card_w}+{RESET}")

    # Countdown (V4 idea 22): live mein qareeb wale signal se pehle 3-2-1
    if signals and not test_mode:
        first_live = next((s for s in signals if s["direction"] in ("UP", "DOWN")), None)
        if first_live:
            fc.countdown_beeps(first_live["dt"], test_mode=False, settings=settings)

    path, root_copy = export_signals(
        signals, config, meta, source, past_check, base_amount, test_mode=test_mode
    )
    print(f"{GREEN}  {len(signals)} Signals exported to {root_copy.name}{RESET}")
    print(f"{CYAN}  (copy: signals/{path.name}){RESET}")
    print_path = rp.print_friendly_list(signals, config, BASE_DIR / "signals_print.txt")
    print(f"{CYAN}  Print list: {print_path.name}{RESET}")
    daily_p = rp.daily_report(RESULTS_FILE, REPORTS_DIR)
    weekly_p = rp.weekly_report(RESULTS_FILE, REPORTS_DIR)
    print(f"{CYAN}  Reports: reports/{daily_p.name}, reports/{weekly_p.name}{RESET}")
    if str(settings.get("excel_export", "on")).lower() == "on":
        _xl_path, xl_note = rp.export_excel(RESULTS_FILE, REPORTS_DIR / "results.xlsx")
        print(f"{CYAN}  {xl_note}{RESET}")
    for gline in rp.winloss_graph(RESULTS_FILE):
        print(f"{CYAN}  {gline}{RESET}")
    print()
    print(f"{GREEN}{BOLD}  *** SIGNAL GENERATION COMPLETE ***{RESET}")
    print(f"{YELLOW}  Tip: Agar signal 17:40 ka hai to trade 17:39:59 par place karen (1 second pehle).{RESET}")
    print(f"{YELLOW}  Bot khud trade nahi lagata. Aap Quotex par khud UP/DOWN dabayenge.{RESET}")
    if test_mode:
        print(f"{YELLOW}  TEST MODE: sample data, live signal nahi.{RESET}")
    else:
        print(f"{GREEN}  LIVE mode. Signal estimate hai.{RESET}")

    record_results(signals, test_mode=test_mode)
    return 0


def main():
    enable_windows_ansi()
    args = sys.argv[1:]
    if "--help" in args or "-h" in args:
        print(__doc__)
        return 0
    if "--offline-check" in args:
        os.environ["TAHIR_FORCE_OFFLINE"] = "1"
        banner()
        print(f"{YELLOW}  Offline check: live data fail wala rasta test ho raha hai.{RESET}")
        candles_1m, candles_5m, candles_15m, source = fetch_live_bundle(14)
        if not candles_1m:
            print(f"{RED}{BOLD}  Live data nahi mila, signal rok diya{RESET}")
            return 2
        print(f"{GREEN}  Live data mila: {source}{RESET}")
        return 0

    if "--history" in args or "--history-asset" in args:
        date_arg = None
        asset_arg = None
        if "--history" in args:
            i = args.index("--history")
            if i + 1 < len(args):
                date_arg = args[i + 1]
        if "--history-asset" in args:
            i = args.index("--history-asset")
            if i + 1 < len(args):
                asset_arg = args[i + 1]
        rows_h = rp.history_search(RESULTS_FILE, date_str=date_arg, asset=asset_arg)
        for line in rp.format_history(rows_h):
            print(f"  {line}")
        return 0

    test_mode = "--test" in args
    forced = None
    if "--test-up-only" in args or "--test-call-only" in args:  # dusra purana hidden alias
        test_mode = True
        forced = "UP"
    if "--test-down-only" in args or "--test-put-only" in args:  # dusra purana hidden alias
        test_mode = True
        forced = "DOWN"

    clear()
    try:
        while True:
            rc = run_once(test_mode=test_mode, forced_direction=forced)
            if test_mode:
                return rc
            print()
            if not ask_yn("GENERATE MORE SIGNALS?", default_yes=False, test_mode=False):
                print(f"{GREEN}  Allah Hafiz.{RESET}")
                return rc
            clear()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}  Band kar diya gaya (Ctrl+C).{RESET}")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
