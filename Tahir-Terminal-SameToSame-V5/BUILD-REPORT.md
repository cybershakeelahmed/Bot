# Tahir Terminal SameToSame V5 - Build Report

Date: 2026-12-06
Base: V4 copied to new workdir (tahir-terminal-same-v5). V1, V2, V3, V4 untouched.
Approval: user 2026-12-06 14:10 PKT - Design A (first design, Gold Premium)
apply as-it-is same-to-same + label fix: signal mein sirf UP / DOWN,
purane direction words user-visible har jagah se hataye gaye.
Plan: Tahir-Terminal-V5-Plan-2026-12-06.md

## Files
- tahir_terminal_bot.py (v5.0.0, Design A Gold Premium UI, UP/DOWN only,
  --test-up-only / --test-down-only flags, chart photo integration)
- signal_checks.py (V2 20 checks + per-slot direction, UP/DOWN values,
  purani files ke values normalize karne wala internal helper)
- future_checks.py (V4 30 future checks, UP/DOWN values,
  purani saved settings ke naam load par UP/DOWN mein badalte hain)
- reports.py (daily/weekly report, graph, history, excel, print - UP/DOWN)
- news_calendar_live.py (live calendar + currency + Medium option, same as V4)
- chart_photo.py (NEW fresh code: chart photo candle pixel reading)
- SETUP.bat (NEW one-click setup), BUILD_EXE.bat (NEW EXE builder)
- START.bat / START.sh (improved: Python na ho to saaf message)
- requirements.txt (questionary + openpyxl + Pillow, sab optional)
- README_RomanUrdu.txt (V5 guide: Design A, UP/DOWN only, SETUP steps,
  chart photo steps, settings keys, honest limits)
- assets.txt (20 editable, same as before)
- data/news_times.txt, data/news_log.csv, data/results.csv,
  data/settings.txt (V4 keys + chart_photo=on)
- signals/.gitkeep, reports/.gitkeep, backup/.gitkeep, chart/.gitkeep

## Design A Gold Premium (preview: Tahir-V5-DesignA-GoldPremium.png)
- Black background, gold border box, bara gold "T A H I R   B O T" banner,
  gray subtitle "PROFESSIONAL TRADING SYSTEM  v5.0.0", gold separator lines.
- Step headers gold border, Summary gold separators.
- Signal rows: gold border box, number + bold time, UP hara / DOWN laal,
  pair, gold Conf, Valid till + news, wajah line, Chart Photo line.
- Clean one-line progress (no carriage-return), lines <110 chars (checked).
- Exact 9 steps, Summary, START SIGNAL GENERATION Y/n, TXT export,
  WIN/LOSS record, questionary arrow keys with number fallback - sab same.

## Label fix (user order 2026-12-06 14:10 PKT)
- Screen, TXT export, print list, reports, Step 6 - har jagah sirf UP / DOWN.
- Step 6 options exactly: "UP Only", "DOWN Only", "Both Directions".
- Internal direction values bhi UP/DOWN ho gaye (code + naye results.csv).
- Purani files (purana results.csv / last_settings.json) ke purane values
  sirf internal mapping se UP/DOWN mein badal jate hain, screen par kabhi
  purana word nahi dikhta.
- Test flags: --test-up-only / --test-down-only. Purane flags sirf hidden
  alias ke tor par code mein hain, help/README mein nahi dikhte.
- Wording: "LIVE mode. Signal estimate hai." Koi guarantee claim nahi.
- Banned word shipped zip mein kahin nahi hai (grep clean).

## Upgrade 1 - One-click setup
- SETUP.bat: Python check (python/py), na mile to saaf message +
  python.org + "Add Python to PATH" note; pip install -r requirements.txt;
  PowerShell se Desktop shortcut "Tahir Terminal Bot"; success message.
- BUILD_EXE.bat: PyInstaller --onefile build (Windows PC par chalta hai,
  honest note: EXE Windows PC par hi banta hai, is VM par nahi ban sakta).
- START.bat: Python na ho to clear message + pause (silent close nahi).
- START.sh: python3 check + pip note.

## Upgrade 2 - Chart photo reading (chart_photo.py, fresh code)
- Sir Quotex chart screenshot (PNG/JPG) chart/ folder mein rakhe.
- Bot newest image parhta hai: PIL pixel analysis, green/red candle
  bodies left-to-right (column color clustering), aakhri 8 mukammal
  candles ki sequence + sab se right wali (forming) candle ka rang/size.
- "Chart Photo:" line Summary, signal cards aur TXT mein aati hai,
  maslan "Aakhri candles: green, green, red - abhi green ban rahi hai".
- Backend vote: forming candle ki direction signal se agree ho to
  confidence +3 (max 99), disagree ho to -5. Kabhi hard-block nahi.
  Binance data primary hai.
- Photo na mile / read fail: "Chart photo nahi mili, data se signal hai".
- Koi vision model / paid API nahi. Sirf PIL. settings chart_photo=off
  se band ho sakta hai.
- Synthetic test: jaan-boojh kar banayi gayi PNG (UP,UP,DOWN,UP,DOWN,DOWN,UP)
  par detection exact mili (sequence + forming + counts).

## Kept from V4 (sab features)
V2 ke 20 checks + V4 ke 30 future features (session, volatility, trend
strength, S/R, breakout, MACD/Bollinger/Stochastic/Pattern votes majority,
RSI divergence, teen timeframe, EMA fresh cross, pair opposite honest limit,
best3, worst skip, news currency, medium news, payout manual, conf-martingale
note, daily amount limit, lagatar loss pause, countdown beep, daily/weekly
reports, win/loss graph, history search, Excel export, auto backup,
last settings, print list), Live News Calendar, Both per-slot,
Binance live-or-stop exit 2, sample sirf --test mein (TEST label).

## Tests (sab run hue, VM par)
- py_compile sab .py files (chart_photo.py samet): PASS
- Banned-word grep staging: CLEAN (0 matches)
- User-visible purane-direction-words grep: --test output 0, TXT 0, print 0: PASS
  (code mein sirf internal legacy-mapping lines hain, output mein nahi)
- chart_photo.py --selftest (synthetic PNG): PASS
  (sequence UP,UP,DOWN,UP,DOWN,DOWN + forming UP + green 4 red 3 exact)
- --test: exit 0, 10 signals UP/DOWN labels only, Chart Photo line
  Summary + cards + TXT mein: PASS
- --test-up-only: exit 0, TXT mein DOWN signals 0, UP signals 8: PASS
- --test-down-only: exit 0, TXT mein UP signals 0, DOWN signals 2,
  baaki WAIT (up-sample par honest behavior, V4 jaisa): PASS
- Chart integration: synthetic chart chart/ mein rakh kar --test:
  Summary line "Aakhri candles: green, green, red, green, red, red -
  abhi green ban rahi hai (total green 4, red 3)", TXT mein
  "chart photo agree (+3)": PASS. Ulta chart (sab DOWN) + --test-up-only:
  TXT mein "chart photo disagree (-5)": PASS. Test image baad mein hata di.
- Legacy: purana results.csv values normalize test + purane direction
  naam direction_mode test: PASS. Purana hidden test flag alias: exit 0.
- --offline-check: exit 2, "Live data nahi mila, signal rok diya": PASS
- --history: exit 0. --help: UP/DOWN wording only: PASS
- Output lines (ANSI strip, character count) sab <110: PASS (max 109)
- Carriage-return grep output mein: 0: PASS
- SETUP.bat / BUILD_EXE.bat / START.bat: files maujood, text check sane.
  Windows .bat is Linux VM par run NAHI ho sakte - sir ke PC par check hoga.
- Zip extracted-copy --test: final packaging check mein (neeche)
- V1/V2/V3/V4 zip hashes unchanged verify hue (final check mein)

## NOT tested
- Real Windows SETUP.bat / START.bat / BUILD_EXE.bat double-click,
  ANSI gold colors, questionary arrow keys, beep sound (sir/helper PC chahiye)
- EXE build (sirf Windows PC par banta hai)
- Binance live fetch V5 ke liye sir ke PC par (VM par Binance FAIL hai,
  V2 sir ke PC par live chala tha, fetch code waisa hi hai)
- Live news calendar sir ke PC par (VM par pehle PASS hai, code same hai)
- Asal Quotex screenshot par chart reading (synthetic PNG par PASS hai;
  asal screenshot ke rang/theme par PC par confirm hoga)
- Real Quotex accuracy - claim nahi ki gayi, signal estimate hai.
  Bot khud trade nahi lagata.
