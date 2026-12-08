TAHIR TERMINAL BOT - Same-to-Same V5 (Roman Urdu Guide for Sir/Helper)
====================================================================
Video reference: Next-Gen Quotex AI Signal Bot (2026) - Trade with Tahir
Link: https://youtu.be/aQi8sMyNgVU

YE KYA HAI?
-----------
Ye ek alag black terminal signal bot hai, video wale Tahir Bot jaisa.
V5 mein Design A Gold Premium hai: kala background, gold border,
bara gold TAHIR BOT banner, gold separator lines, aur gold border
wali signal rows (number + time, UP hara / DOWN laal, pair, gold Conf).
9 steps, START par naya terminal - sab pehle jaisa same hai.
Backend mein V2 ke 20 checks + V4 ke 30 future features sab hain.
V5 mein 2 nayi cheezen hain: (1) One-click SETUP.bat, (2) Chart photo
reading (chart folder wali screenshot se candle rang parhta hai).
Signal labels sirf UP aur DOWN hain. Screen, TXT, print list aur
reports - har jagah sirf UP / DOWN likha aata hai.
Ye code isi terminal ke liye naya likha gaya hai, dusre kisi bot se
code copy nahi kiya gaya.
Bot sirf future time wale UP / DOWN signals ki list banata hai aur
.txt file export karta hai. Bot khud Quotex par trade NAHI lagata.
Insaan khud Quotex par us time par UP/DOWN dabata hai.

SACH BAAT - PEHLE PARHEN
------------------------
1. LIVE mode. Signal estimate hai. Profit ki KOI guarantee nahi hai.
   Risk user ka apna hai.
2. Normal run mein Binance live data zaroori hai. Live data na mile to
   bot ruk jayega: "Live data nahi mila, signal rok diya".
   Fake signal live keh kar nahi banega.
3. TEST mode (--test) sirf code check ke liye hai. Usmein fixed sample
   candles use hoti hain aur screen par saaf likha aata hai ke ye
   live signals nahi hain.
4. Video mein sirf 2 trades dikhayi gayi theen, dono WIN batayi gayi theen.
   Baaki 8 signals ka result video mein nahi dikhaya gaya.
5. Video mein candle pattern ki list ya count NAHI dikhaya gaya tha.
   Sirf 5 strategy ke naam dikhe thay: 1st, 2nd, 3rd, 4th, Adaptive.
   Andar ka formula video mein nahi bataya gaya.
6. Is bot ki strategies HAMARI definitions hain, video ke formulas nahi:
   - 1st Strategy = EMA trend (EMA9 vs EMA21)
   - 2nd Strategy = RSI
   - 3rd Strategy = Momentum (aakhri 5 candles)
   - 4th Strategy = EMA + RSI
   - Adaptive Strategy = EMA + RSI + Momentum, teeno ki majority vote
7. Data: Binance free public BTCUSDT 1m + 5m + 15m live candles proxy
   analysis ke liye use hoti hain. Ye Quotex OTC ka asal data NAHI hai.
8. Assets: Video screen par "Found 77 available assets" likha tha,
   lekin poori 77 ki list video mein scroll karke nahi dikhayi gayi.
   assets.txt mein 20 editable pairs hain. Aap edit kar sakte hain.
9. Chart photo: bot sirf candle ke RANG (green/red) parhta hai, photo
   ki har cheez nahi samajhta. Chart vote sirf confidence +3/-5 karta
   hai, signal ko kabhi hard-block nahi karta. Data hi asal hai.

PEHLI DAFA SETUP (Windows, Sir/Helper ke liye)
----------------------------------------------
1. Is zip ko kisi folder mein extract karen, jaise Desktop\TahirTerminal\
2. SETUP.bat par double-click karen. Ye khud:
   - Python check karega. Python na ho to saaf message aayega:
     https://www.python.org/downloads/ se Python install karen aur
     install karte waqt "Add Python to PATH" par tick zaroor lagayen,
     phir SETUP.bat dobara chalayen.
   - Libraries install karega (questionary, openpyxl, Pillow).
   - Desktop par "Tahir Terminal Bot" shortcut banayega.
3. Internet ON rakhen (live data ke liye zaroori hai).
4. Desktop shortcut ya START.bat double-click karen.
   Ek NAYA kala terminal window khulega, bot wahan chalega.
   Agar Python na ho to START.bat saaf message dikhayega, chupke
   se band nahi hoga.
5. Menu mein Arrow Keys + Enter use karen (agar questionary install hai).
   Agar arrow menu na aaye to number likh kar Enter dabayen.
   Asset wale step mein Spacebar se select, Enter se aage.
6. EXE banana ho to BUILD_EXE.bat chalayen (Windows PC par hi banta
   hai). EXE dist\TahirTerminalBot.exe mein bane ga. EXE zaroori
   nahi hai, START.bat se bhi bot chalta hai.

CHART PHOTO KAISE USE KAREN?
----------------------------
1. Quotex par chart kholen, us ki screenshot len (PNG ya JPG).
2. Screenshot ko is folder ke andar wale chart\ folder mein rakhen.
3. Bot chalane par sab se nayi photo khud parhi jayegi.
4. Summary, signal cards aur TXT mein line aayegi, maslan:
   "Chart Photo: Aakhri candles: green, green, red - abhi green ban rahi hai"
5. Chart ki direction signal se mile to confidence +3 (zyada se
   zyada 99), na mile to -5. Signal kabhi chart ki wajah se rukta nahi.
6. Photo na ho ya parhi na jaye to line aayegi:
   "Chart photo nahi mili, data se signal hai" - signal data se hi bane ga.
7. Chart photo band karna ho to data\settings.txt mein chart_photo=off likhen.

TEST RUN (bina type kiye, sirf code check)
------------------------------------------
Automated code tests chalane ke liye:
  python -m unittest discover -s tests -v

Terminal demo (fixed sample candles, live data nahi):
  python tahir_terminal_bot.py --test
Ye video wali choices auto lega: Quotex, OTC, 1 Step Martingale,
14 Days, News Enable, Both Directions, USD/DZD (OTC), Adaptive, 10 Signals.
Screen par TEST likha aayega aur sample candles use hongi.
Signals_YYYY-MM-DD_HH-MM-SS.txt file ban jayegi jismein wajah,
confidence, expiry, martingale note aur Chart Photo line hoga.
Sirf UP check:    python tahir_terminal_bot.py --test-up-only
Sirf DOWN check:  python tahir_terminal_bot.py --test-down-only
Offline rasta check: python tahir_terminal_bot.py --offline-check
Chart photo check:   python chart_photo.py --selftest

9 STEPS (video wale exact)
--------------------------
1. Platform: Quotex / Pocket Option / Binomo / Other Platforms
2. Market: Real Market / OTC Market / Both Markets
3. Martingale: 1 se 5 Steps (Conservative se Maximum risk tak)
   Note: Martingale risky hota hai. Loss par amount barhana paisa
   khatam kar sakta hai. Samajh kar use karen.
4. Analysis Period: 2 / 3 / 5 / 7 / 14 Days
5. News Filter: Enable / Disable
   Enable ho to live calendar + file tracking ON rehti hai.
   Apni manual timings data\news_times.txt ke upar wale hisse mein
   HH:MM likhen, LIVE section bot khud update karega.
6. Direction: UP Only (sirf UP) / DOWN Only (sirf DOWN) /
   Both Directions (UP + DOWN mix, har slot alag analysis)
7. Asset: Found 77 available assets (video wording), assets.txt se select
8. Strategy: 1st / 2nd / 3rd / 4th / Adaptive Strategy - AI powered
9. Signal Count: 10 / 25 / 50 / 100 Signals

Phir TRADING CONFIGURATION SUMMARY aati hai (Next News time aur
Chart Photo line ke sath), phir START SIGNAL GENERATION? (Y/n),
phir gold line ke saath generation, phir GENERATED TRADING SIGNALS
ki future list, phir .txt export, phir SIGNAL GENERATION COMPLETE,
phir GENERATE MORE SIGNALS? (y/n).

SIGNAL KAISE USE KAREN?
-----------------------
- Design A Gold Premium: har signal gold border wali row mein aata hai:
  number, bara time, UP hara ya DOWN laal, pair, gold Conf,
  Valid till, chhoti wajah line aur Chart Photo line.
  Progress bhi ek saaf line mein aata hai, overlap wala bar nahi hai.
- WAIT ya SKIP (NEWS) wale signal par trade na karen.
- Video wali tip: Agar signal 17:40 ka hai to trade 17:39:59 par
  place karen, matlab 1 second pehle.
- Trade aap khud Quotex par lagayenge. Bot auto-trade nahi karta.
- Baad mein bot WIN/LOSS record karne ka pooch sakta hai.
  LOSS par wajah bhi poochega. Record data\results.csv mein save hota hai.

BACKEND CHECKS (signal se pehle sab check hota hai)
---------------------------------------------------
V2 ke 20 checks:
1. Time Gap: har signal ke darmiyan kam se kam 2 minute gap.
2. Pichla Result: lagatar 2 ya zyada LOSS hon to naya signal WAIT.
3. Asset Rank: movement flat ho to asset skip/WAIT.
4. Direction: UP Only = sirf UP, DOWN Only = sirf DOWN, Both = har
   time slot alag re-analyze hota hai, is liye list mein UP aur
   DOWN dono aa sakte hain.
5. Candle Size: bahut choti ya bahut bari candle par WAIT.
6. Wick Rejection: lambi wick ke against signal block.
7. Do Timeframe: 1m aur 5m dono ek direction hon tabhi final.
8. News Hard Block + Live Calendar: News Filter Enable ho to har
   generation par Forex Factory ke free weekly calendar se sirf
   High impact news ke times live aate hain, Pakistan Time (PKT)
   mein badal kar data\news_times.txt ke LIVE section mein save
   hote hain. Manual times file ke upar wale hisse mein rehte hain.
   News ke 15 minute ke andar wala signal SKIP (NEWS) hota hai aur
   data\news_log.csv mein record banta hai. Calendar fail ho to
   bot rukta nahi, purani file ke times use hote hain.
9. Martingale Note: TXT mein next amount ka note. Base amount
   data\settings.txt mein base_amount se badal sakte hain.
10. Expiry: har signal ke sath Valid till time (signal time + 60 second).
11. Duplicate Guard: same time+asset+direction dobara nahi aata.
12. Confidence Score 0-100: 70 se kam ho to WAIT.
13. Loss Wajah Diary: LOSS par wajah data\results.csv mein save
    hoti hai, dobara wohi wajah ho to warning.
14. Best Time Window: purane results se ghante ka win% check.
15. Asset Win Report: har asset ka win% Summary mein.
16. Beep: signal time se pehle terminal beep (qareeb wale signal par).
17. TXT Wajah Line: har signal ke neeche wajah ki line.
18. Past Data Check: live list se pehle purani candles par estimate
    check. Ye guarantee nahi hai.
19. Din Stop Rule: aaj ke 3 LOSS ho jayen to bot ruk jata hai.
20. Final Strong Lock: aakhir mein kamzor signals hat jate hain.

V4 ke 30 future features (sab add hain):
1. Session Time Filter (settings session_windows, PKT)
2. Volatility Meter (ATR %, settings min/max)
3. Trend Strength Score (0-100, settings trend_min)
4. Support/Resistance block
5. Breakout confirm (S/R block khatam)
6. MACD Vote, 7. Bollinger Vote, 8. Stochastic Vote,
   10. Candle Pattern Vote (Engulfing/Hammer/Shooting Star/Doji -
   hamara apna check, video wala nahi). Rule: extra votes ki
   MAJORITY direction ke saath ho aur koi hard block na ho tabhi
   final signal. Majority against ho to WAIT.
9. RSI Divergence block
11. Teen Timeframe: 1m+5m+15m teeno ek direction hon tabhi final.
12. EMA Fresh Cross note + confidence bonus
13. Pair Opposite: HONEST LIMIT - sirf ek BTCUSDT proxy hai.
14. Best 3 Asset summary mein
15. Worst Asset Auto Skip (lagatar 3 LOSS)
16. News Currency Filter (USD news sirf USD pairs ko rokti hai)
17. Medium News Option (settings news_medium=on/off, default off)
18. Payout Manual Note (settings payout_percent sir ki entry hai,
    BOT ASAL PAYOUT NAHI JANTA, khali = check off)
19. Confidence Martingale Note (kam confidence par WARNING)
20. Daily Amount Limit (settings daily_amount_limit, 0=off)
21. Lagatar Loss Pause (settings loss_pause_count/minutes)
22. Signal Countdown 3-2-1 beep (settings countdown=off se band)
23. Daily Report: reports/daily_YYYY-MM-DD.txt
24. Weekly Report: reports/weekly_YYYY-Www.txt
25. Win/Loss Graph (terminal ASCII, aakhri 20 results)
26. History Search: --history YYYY-MM-DD / --history-asset NAME
27. Excel Export: reports/results.xlsx (openpyxl na ho to CSV fallback)
28. Auto Backup: backup/YYYYMMDD-HHMMSS (aakhri backup_keep rakhe jate hain)
29. Last Settings Yaad: "Last settings use karen?" dobara chalane par
30. Print Friendly List: signals_print.txt

V5 ke 2 naye features:
31. One-Click Setup: SETUP.bat (Python check + libraries + Desktop
    shortcut) aur BUILD_EXE.bat (Windows PC par EXE builder).
32. Chart Photo Reading: chart\ folder ki screenshot se green/red
    candles parhta hai. Agree par confidence +3 (max 99), disagree
    par -5. Hard-block kabhi nahi, data primary hai.

SETTINGS (data/settings.txt, key=value)
---------------------------------------
base_amount, session_windows, volatility_min, volatility_max,
trend_min, payout_percent, payout_min, daily_amount_limit,
loss_pause_count, loss_pause_minutes, news_medium, countdown,
excel_export, backup_keep, chart_photo (on/off).

FILES KI LIST
-------------
- tahir_terminal_bot.py  : Asal bot V5 (Pure Python, koi paid API nahi)
- signal_checks.py       : 20 backend checks + per-slot direction
- future_checks.py       : V4 ke 30 future checks
- reports.py             : Daily/weekly report, graph, history, Excel, print
- news_calendar_live.py  : Live news calendar (Forex Factory free JSON)
- chart_photo.py         : V5 chart photo reading (PIL pixel analysis)
- SETUP.bat              : One-click setup (Python + libraries + shortcut)
- BUILD_EXE.bat          : Windows PC par EXE builder (PyInstaller)
- START.bat              : Windows par double-click, naya terminal khulta hai
- START.sh               : Linux/macOS launcher
- requirements.txt       : questionary + openpyxl + Pillow (sab optional)
- assets.txt             : Editable pairs ki list
- chart\                 : Quotex chart screenshot yahan rakhen (PNG/JPG)
- data\news_times.txt    : News times (HH:MM, ek line mein ek)
- data\news_log.csv      : News block hue signals ka record
- data\results.csv       : WIN/LOSS + wajah record (header ready hai)
- data\settings.txt      : Saari settings (upar wali list dekhen)
- signals\               : Exported signal .txt files yahan bhi banti hain
- reports\               : Daily/weekly reports aur results.xlsx
- backup\                : Auto backup copies
- README_RomanUrdu.txt   : Ye guide
- BUILD-REPORT.md        : Build aur test report

MASLA HO TO?
------------
- "Python nahi mila" aaye to Python install karen aur
  "Add Python to PATH" tick karen, phir SETUP.bat chalayen.
- Rang na dikhen to Windows Terminal ya naye Command Prompt mein chalayen.
- "Live data nahi mila, signal rok diya" aaye to internet check karen.
  Bot fake signal nahi banayega.
- "Aaj band - 3 loss ho gaye" aaye to aaj ke results mein 3 LOSS hain.
- Chart Photo line mein "nahi mili" aaye to chart\ folder mein
  screenshot rakhen aur Pillow install check karen (SETUP.bat).

Aakhri baat: LIVE mode. Signal estimate hai. Paisa aapka hai,
risk bhi aapka hai. Bot sirf ek tool hai, guarantee nahi.
