# Future Upgrade Roadmap — Tahir Terminal

This is a proposal, not a claim that these features exist. Prioritize reliability and measured results before adding complexity. Safe operating boundary: research, analysis, alerts, and simulated/paper trades only; no real-account order placement or credential collection. An “AI agent” label should only be used for capabilities actually implemented and tested.

## A. Reliability and engineering
1. Build a pytest/unittest suite for signal checks.
2. Add coverage reporting and a minimum coverage target.
3. Add CI to compile and run tests on every change.
4. Add typed data models for candles, signals, and results.
5. Validate configuration values and show actionable errors.
6. Version settings and migrate old settings safely.
7. Add structured logging with levels and rotation.
8. Add a diagnostic command that checks dependencies and paths.
9. Add deterministic test fixtures and fixed clocks.
10. Add graceful shutdown and recovery from interrupted runs.
11. Make exports atomic to avoid partial files.
12. Validate CSV headers and safely handle malformed rows.
13. Add database-backed storage option with schema migrations.
14. Add a data retention and cleanup policy.
15. Add a dependency lock file and vulnerability checks.
16. Add cross-platform tests for Linux, macOS, and Windows.
17. Make test mode write only into a temporary output directory.
18. Add machine-readable JSON output alongside text output.
19. Add application version/build information to reports.
20. Provide a reproducible packaging and release checklist.

## B. Market data quality
21. Add explicit provider adapters rather than mixing fetch logic.
22. Record provider, retrieval time, and timezone for every data batch.
23. Validate candle ordering, duplicates, gaps, and OHLC consistency.
24. Reject stale market data with a configurable age limit.
25. Retry transient network failures with bounded backoff.
26. Add request timeouts and clear provider error categories.
27. Cache public data with freshness metadata.
28. Add provider health status and latency summaries.
29. Compare independent public feeds when available.
30. Clearly distinguish exchange data from OTC broker prices.
31. Store raw historical responses for reproducibility where permitted.
32. Normalize timestamps to UTC internally and display local time explicitly.
33. Detect daylight-saving/timezone conversion edge cases.
34. Add a market-session calendar and holiday awareness.
35. Add data-quality scores that can suppress analysis.
36. Add feed replay for debugging from saved data.
37. Add rate-limit handling and request budgeting.
38. Report missing-data intervals instead of silently filling them.
39. Add instrument metadata and symbol validation.
40. Add user-visible source attribution to every signal/report.

## C. Backtesting and validation
41. Build a historical-data backtest engine with explicit assumptions.
42. Use walk-forward evaluation rather than fitting to the full dataset.
43. Keep a held-out validation period untouched during tuning.
44. Include payout, spread, fees, and execution delay assumptions.
45. Model expiry and signal-to-entry timing precisely.
46. Track sample count and uncertainty with every performance metric.
47. Compare strategies against simple baselines.
48. Track drawdown, streaks, expectancy, and risk of ruin.
49. Test sensitivity to small parameter changes.
50. Add out-of-sample reports by asset and timeframe.
51. Prevent look-ahead bias in candle/window handling.
52. Include delisted/unavailable instruments where data allows.
53. Record every experiment's code/config/data fingerprint.
54. Use bootstrap confidence intervals for performance summaries.
55. Add leakage checks and data-snooping warnings.
56. Add a paper-trading mode before any live-use consideration.
57. Compare paper results with backtest assumptions.
58. Track signal outcomes without selectively omitting losses.
59. Publish a reproducibility bundle for each evaluation.
60. Block performance claims unless sample-size and validation requirements pass.

## D. Signal transparency and controls
61. Rename confidence to “heuristic score” unless calibrated empirically.
62. Show which checks voted, blocked, or had insufficient data.
63. Separate hard safety blocks from soft indicator votes.
64. Add a “no signal” result instead of forcing a direction.
65. Add uncertainty/quality flags distinct from directional labels.
66. Make thresholds visible and explain their effects.
67. Add an audit trail for configuration changes.
68. Add duplicate-signal and stale-signal protections with tests.
69. Add maximum signals per time window.
70. Add per-session and per-asset limits for analysis generation.
71. Make news-calendar failure status visible; do not imply fresh coverage.
72. Show calendar timestamp, timezone, and source on outputs.
73. Add tests for manual and fetched news windows.
74. Add screenshot-read quality diagnostics; do not let it silently sway scores.
75. Add a switch to disable each optional heuristic independently.
76. Make signal explanations bounded, factual, and reproducible.
77. Distinguish historical statistics from future estimates.
78. Track score calibration only after enough labeled outcomes exist.
79. Add alerts when recent live results diverge materially from validation.
80. Keep clear risk disclosures in terminal, exports, and documentation.

## E. Paper-trading and user experience
81. Add a virtual balance with configurable simulated starting funds.
82. Simulate orders only after an explicit paper-mode selection.
83. Model payout and expiry assumptions transparently.
84. Record simulated entry, exit, and slippage assumptions.
85. Provide a paper-trade ledger with immutable event history.
86. Add pause/resume controls and an emergency stop for simulation.
87. Add a review screen before a batch of simulated entries.
88. Add daily/weekly paper summaries including losses and drawdowns.
89. Add export/import for a user's own paper-trade journal.
90. Add accessible terminal navigation and non-color signal indicators.
91. Add a read-only local dashboard using relative/local-safe URLs.
92. Add desktop notifications that can be disabled.
93. Add localization for Roman Urdu and English.
94. Add a setup wizard that confirms timezone and data source.
95. Add a privacy page describing all locally stored information.

## F. Responsible “AI agent” additions
96. Add a read-only research assistant that explains existing checks, not invents live data.
97. Require citations/provenance for any external research summary.
98. Add a tool permission allowlist; no arbitrary shell or trading tools.
99. Require human confirmation for any consequential action, with no live-order feature by default.
100. Add an agent activity log, clear stop control, and bounded task/time limits.

## Suggested implementation order

**Phase 1:** tests, config validation, data freshness/quality checks, truthful score wording, and clean test outputs.  
**Phase 2:** reproducible historical backtest, paper trading, and transparent reports.  
**Phase 3:** read-only assistant and optional dashboard after privacy/security review.  

Do not implement features just to reach a count. Validate each phase before relying on it; more indicators or an “AI” label do not establish an edge.
