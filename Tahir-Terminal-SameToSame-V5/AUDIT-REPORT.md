# Tahir Terminal SameToSame V5 — Code Audit

Audit date: 2026-12-07  
Scope: repository contents, launcher/dependency/docs review, Python compilation, CLI help, offline failure path, TEST run, chart self-test, unittest discovery. This is a code/behavior review, **not** a validation of trading performance or a live Windows/Quotex test.

## Executive summary

This is a Python terminal application that generates estimated, future-timed UP/DOWN labels from public Binance candle data, exports text reports, and has optional news-calendar, chart-image, and reporting features. It does **not** place trades. Syntax compilation passed; TEST mode completed with exit code 0; the offline-data failure path correctly stopped with exit code 2. However, this environment does not have Pillow, so the documented chart self-test fails. `unittest` discovers no tests. The build report therefore cannot be independently reproduced in full from this checkout/environment. Do not treat confidence scores, labels, or the strategy names as evidence of predictive accuracy.

## What is in the project

- `tahir_terminal_bot.py`: CLI/menu, configuration, signal generation orchestration and export.
- `signal_checks.py`: primary signal validation / blocking rules.
- `future_checks.py`: additional indicators, filters and reporting-related checks.
- `news_calendar_live.py`: optional calendar fetch and news-time handling.
- `chart_photo.py`: optional pixel/color heuristic for chart screenshots; requires Pillow.
- `reports.py`: reports and export helpers.
- `assets.txt`, `data/`: editable assets, settings, news times, and results.
- `SETUP.bat`, `START.bat`, `START.sh`, `BUILD_EXE.bat`: setup, launch, and Windows packaging helpers.
- `README_RomanUrdu.txt`, `BUILD-REPORT.md`: usage guide and prior build/test claims.

## Checks performed and results

| Check | Result | Notes |
|---|---|---|
| `python -m compileall -q .` | PASS | All Python files compile. |
| CLI `--help` | PASS | Help renders and documents modes. |
| `--test` | PASS, exit 0 | Generated 10 sample slots and exports. This is a deterministic/sample-data path, not a live market test. |
| `--offline-check` | Expected stop, exit 2 | Printed “Live data nahi mila, signal rok diya”; no fallback signal was emitted. |
| `chart_photo.py --selftest` | FAIL in this environment | `ModuleNotFoundError: No module named 'PIL'`. Install project requirements to exercise this optional feature. |
| `python -m unittest discover -v` | No tests found | Output: “Ran 0 tests”. There is no automated regression suite discoverable by unittest. |
| Working tree after checks | Clean | Generated outputs were removed/restored; audit report is the only intended addition. |

## Issues and risks (ranked)

### High — No automated regression tests
`unittest discover` finds zero tests. The prior `BUILD-REPORT.md` lists many manual checks, but those are not an executable test suite and cannot protect later edits. Add tests for direction filtering, confidence/wait thresholds, time/expiry handling, news blocking, persistence, and exports.

### High — Prediction quality is not demonstrated
The code uses heuristic indicators and reports a confidence number, but there is no independently verifiable backtest, out-of-sample evaluation, calibration, or recorded performance evidence in the repository. A value such as `Conf 95` must not be interpreted as a 95% chance of winning. The README's risk disclaimers are appropriate; keep them prominent and avoid presenting these outputs as validated trading advice.

### Medium — Optional chart feature is unverified here
The Pillow dependency is declared, but absent in the current environment, so the chart self-test failed before exercising image parsing. The README says missing/unreadable chart photos fall back to data-only signals; verify this behavior after installing requirements and with representative real screenshots. Pixel color detection can be sensitive to theme, anti-aliasing, overlays, and image scaling.

### Medium — External data and platform mismatch
The guide itself states that Binance data is a proxy and is not Quotex OTC data. A live-data fetch passing would only show data availability, not that the feed matches the traded instrument, price, expiry, or broker execution. News-calendar access and live fetch behavior were not validated in this environment.

### Medium — README/build report claims exceed what was reproduced
Compilation, TEST mode, and the offline path reproduced. Chart self-test did not (missing Pillow), and there are no discoverable tests. Windows batch scripts, EXE build, real calendar access, real chart screenshots, and live market behavior were not run. Keep those claims marked as previously tested/not tested rather than implying this audit reproduced them.

### Low — Runtime writes into the project tree
A TEST run writes signal copies, print output, report files, backups, and export data in-place. These are expected application behaviors, but running checks can dirty the checkout. Consider separating test output into a temporary directory and adding/using ignore rules for runtime artifacts.

## Recommended next steps

1. Add a small automated test suite and a single documented command to run it.
2. Install `requirements.txt`, rerun the chart self-test, and add failure/fallback tests for absent or invalid images.
3. Test Windows setup/launch/EXE scripts on Windows; test live feed/calendar only as integration checks and never equate those with trading efficacy.
4. Add a reproducible backtest using historical data, realistic payout/fees, expiry timing, and a held-out period before making any performance claims.
5. Clarify in the UI that confidence is a heuristic score, not a calibrated probability, if that is not already stated in each relevant output.
