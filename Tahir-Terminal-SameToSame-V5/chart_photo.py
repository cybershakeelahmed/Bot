"""Chart Photo reading (V5, fresh code for this bot only).

Sir Quotex chart ka screenshot (PNG/JPG) chart/ folder mein rakhe.
Bot newest image parh kar green/red candle bodies left-to-right
detect karta hai (column color clustering, pure Python + PIL).
Koi vision model / paid API nahi hai.

Chart read sirf extra vote hai: signal direction se agree ho to
confidence +3 (max 99), disagree ho to -5. Kabhi hard-block nahi.
Binance data hi primary hai. Photo na mile / read fail ho to
data-only signal banta hai, saaf note ke saath.
"""
import os
from pathlib import Path

EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")


def find_newest_chart(chart_dir):
    """chart/ folder ki sab se nayi image file, warna None."""
    d = Path(chart_dir)
    if not d.is_dir():
        return None
    files = [p for p in d.iterdir() if p.is_file() and p.suffix.lower() in EXTS]
    if not files:
        return None
    return max(files, key=lambda p: p.stat().st_mtime)


def _is_green(r, g, b):
    return g > 90 and g > r + 25 and g > b + 10


def _is_red(r, g, b):
    return r > 90 and r > g + 25 and r > b + 10


def analyze_chart_image(path, max_width=900):
    """Image se candle sequence detect karo.

    Return dict:
      ok: bool, sequence: ["UP"/"DOWN", ...] (aakhri 8 mukammal candles),
      forming: "UP"/"DOWN"/None (sab se right wali candle),
      forming_size: int (pixel height), green_count, red_count,
      line: Roman simple line, error: wajah agar fail.
    """
    try:
        from PIL import Image
    except Exception:
        return {"ok": False, "error": "Pillow library nahi mili",
                "sequence": [], "forming": None, "line": ""}
    try:
        img = Image.open(path).convert("RGB")
    except Exception as e:
        return {"ok": False, "error": f"image khul nahi saki ({e})",
                "sequence": [], "forming": None, "line": ""}
    w, h = img.size
    if w > max_width:
        img = img.resize((max_width, max(1, int(h * max_width / w))))
        w, h = img.size
    px = img.load()
    min_col = max(6, int(h * 0.015))  # candle body ki kam se kam height
    col_kind = []  # har column: "G", "R" ya None + count
    for x in range(w):
        g = r = 0
        for y in range(h):
            pr, pg, pb = px[x, y]
            if _is_green(pr, pg, pb):
                g += 1
            elif _is_red(pr, pg, pb):
                r += 1
        if g >= min_col and g >= r:
            col_kind.append(("G", g))
        elif r >= min_col:
            col_kind.append(("R", r))
        else:
            col_kind.append((None, 0))
    # Contiguous candle columns ko groups mein joro (chhota gap merge).
    groups = []
    cur = None
    gap = 0
    for x, (kind, cnt) in enumerate(col_kind):
        if kind:
            if cur is None:
                cur = {"start": x, "end": x, "g": 0, "r": 0, "maxh": 0}
            cur["end"] = x
            cur["g" if kind == "G" else "r"] += cnt
            cur["maxh"] = max(cur["maxh"], cnt)
            gap = 0
        elif cur is not None:
            gap += 1
            if gap > 2:
                groups.append(cur)
                cur = None
                gap = 0
    if cur is not None:
        groups.append(cur)
    # Bohat patle groups (noise / text) hatao.
    groups = [g for g in groups if g["end"] - g["start"] >= 1 and g["maxh"] >= min_col]
    if len(groups) < 3:
        return {"ok": False, "error": "chart par candles saaf nahi mileen",
                "sequence": [], "forming": None, "line": ""}
    candles = []
    for g in groups:
        direction = "UP" if g["g"] >= g["r"] else "DOWN"
        candles.append({"direction": direction, "size": g["maxh"]})
    forming = candles[-1]
    sequence = [c["direction"] for c in candles[:-1]][-8:]
    green_count = sum(1 for c in candles if c["direction"] == "UP")
    red_count = sum(1 for c in candles if c["direction"] == "DOWN")
    words = ["green" if s == "UP" else "red" for s in sequence]
    forming_word = "green" if forming["direction"] == "UP" else "red"
    line = (f"Aakhri candles: {', '.join(words)} - "
            f"abhi {forming_word} ban rahi hai "
            f"(total green {green_count}, red {red_count})")
    return {"ok": True, "sequence": sequence, "forming": forming["direction"],
            "forming_size": forming["size"], "green_count": green_count,
            "red_count": red_count, "line": line, "error": ""}


def chart_vote(result):
    """Chart ka vote: forming candle ki direction, warna last candle."""
    if not result or not result.get("ok"):
        return None
    if result.get("forming") in ("UP", "DOWN"):
        return result["forming"]
    seq = result.get("sequence") or []
    return seq[-1] if seq else None


def read_chart(chart_dir):
    """Return (result_or_None, note_line). Note hamesha user ko dikhti hai."""
    path = find_newest_chart(chart_dir)
    if path is None:
        return None, "Chart photo nahi mili, data se signal hai"
    result = analyze_chart_image(path)
    if not result.get("ok"):
        return None, f"Chart photo parhi nahi gayi ({result.get('error', '')}), data se signal hai"
    result["file"] = path.name
    return result, result["line"]


def make_synthetic_chart(path, pattern=("UP", "UP", "DOWN", "UP", "DOWN", "DOWN", "UP")):
    """Test ke liye jaan-boojh kar green/red candles wali PNG banao."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (700, 400), (20, 20, 30))
    d = ImageDraw.Draw(img)
    x = 40
    for i, direction in enumerate(pattern):
        color = (0, 200, 90) if direction == "UP" else (230, 50, 50)
        top = 120 + (i % 3) * 20
        bottom = top + 90
        cx = x + 12
        d.line([(cx, top - 25), (cx, bottom + 25)], fill=color, width=2)
        d.rectangle([x, top, x + 24, bottom], fill=color)
        x += 80
    img.save(path)
    return path


def selftest():
    """Synthetic chart bana kar detection verify karo. (ok, detail)"""
    import tempfile
    pattern = ("UP", "UP", "DOWN", "UP", "DOWN", "DOWN", "UP")
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "synthetic_chart.png")
        make_synthetic_chart(p, pattern)
        res = analyze_chart_image(p)
    if not res.get("ok"):
        return False, f"synthetic read fail: {res.get('error')}"
    got_seq = res["sequence"]
    want_seq = list(pattern[:-1])
    ok = got_seq == want_seq and res["forming"] == pattern[-1]
    detail = (f"sequence got={got_seq} want={want_seq} "
              f"forming got={res['forming']} want={pattern[-1]} "
              f"green={res['green_count']} red={res['red_count']}")
    return ok, detail


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        ok, detail = selftest()
        print(("PASS " if ok else "FAIL ") + detail)
        raise SystemExit(0 if ok else 1)
    print("chart_photo.py - bot ke andar use hota hai. Test: --selftest")
