import unittest
from datetime import datetime, timedelta

import io
from contextlib import redirect_stdout

import signal_checks as checks
import tahir_terminal_bot as bot


class SignalCheckTests(unittest.TestCase):
    def test_test_banner_never_claims_live_mode(self):
        output = io.StringIO()
        with redirect_stdout(output):
            bot.banner(test_mode=True)
        self.assertIn("TEST MODE", output.getvalue())
        self.assertNotIn("LIVE mode", output.getvalue())

    def test_ema_empty(self):
        self.assertEqual(checks.ema([], 9), 0.0)

    def test_ema_short_series_returns_last(self):
        self.assertEqual(checks.ema([1.0, 2.0], 9), 2.0)

    def test_direction_mode_up(self):
        self.assertEqual(checks.direction_mode("UP Only"), "UP")

    def test_direction_mode_down(self):
        self.assertEqual(checks.direction_mode("DOWN Only"), "DOWN")

    def test_direction_mode_both(self):
        self.assertEqual(checks.direction_mode("Both Directions"), "BOTH")

    def test_direction_lock_preserves_both_as_unlocked(self):
        self.assertEqual(checks.direction_lock("UP", "Both Directions", ["A", "B"]),
                         {"A": None, "B": None})

    def test_direction_lock_enforces_up(self):
        self.assertEqual(checks.direction_lock("DOWN", "UP Only", ["A"]), {"A": "UP"})

    def test_make_future_times_are_increasing_and_gap_is_at_least_two(self):
        start = datetime(2026, 12, 7, 12, 0)
        times = checks.make_future_times(8, start=start)
        self.assertEqual(len(times), 8)
        self.assertTrue(all(b - a >= timedelta(minutes=2)
                            for a, b in zip(times, times[1:])))

    def test_ensure_time_gap_pushes_colliding_slots_forward(self):
        start = datetime(2026, 12, 7, 12, 0)
        times = checks.ensure_time_gap([start, start, start], min_gap_min=2)
        self.assertEqual(times, [start, start + timedelta(minutes=2),
                                 start + timedelta(minutes=4)])

    def test_normalize_legacy_direction(self):
        self.assertEqual(checks.normalize_direction(" CALL "), "UP")
        self.assertEqual(checks.normalize_direction("put"), "DOWN")

    def test_slot_window_empty_candles(self):
        self.assertEqual(checks.slot_window([], 0, 1), [])

    def test_slot_window_returns_recent_window(self):
        candles = list(range(150))
        self.assertEqual(checks.slot_window(candles, 0, 1, window_size=20),
                         candles[-20:])

    def test_stop_rule_requires_loss_limit(self):
        rows = [
            {"date": "2026-12-07", "result": "LOSS"},
            {"date": "2026-12-07", "result": "WIN"},
            {"date": "2026-12-07", "result": "LOSS"},
        ]
        self.assertFalse(checks.stop_rule(rows, today="2026-12-07", limit=3))
        rows.append({"date": "2026-12-07", "result": "LOSS"})
        self.assertTrue(checks.stop_rule(rows, today="2026-12-07", limit=3))

    def test_today_loss_count_ignores_other_dates(self):
        rows = [
            {"date": "2026-12-06", "result": "LOSS"},
            {"date": "2026-12-07", "result": "LOSS"},
        ]
        self.assertEqual(checks.today_loss_count(rows, today="2026-12-07"), 1)


if __name__ == "__main__":
    unittest.main()
