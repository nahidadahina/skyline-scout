"""Tests for the aggregate-derived replay timeline."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analysis import events_visible_at, replay_timeline, sector_cell


def tendency(ability: str, zone: str, avg_time_s: float) -> dict:
    return {"ability": ability, "zone": zone, "hits": 3, "sample": 5,
            "share": 0.6, "avg_time_s": avg_time_s}


class TestReplay(unittest.TestCase):
    def test_timeline_sorting_fields_and_labelling(self) -> None:
        tendencies = [
            tendency("Smoke", "B Site", 20),
            tendency("Trap", "Sector B1", 10),
            tendency("Flash", "Sector C3", 10),
        ]
        timeline = replay_timeline(tendencies)
        self.assertEqual(timeline["duration_s"], 100.0)
        self.assertIsInstance(timeline["duration_s"], float)
        self.assertEqual(timeline["source_kind"], "aggregate_mean_cast_times")
        self.assertIs(timeline["is_real_round"], False)
        self.assertEqual(timeline["events"], [
            {"t_s": 10.0, "ability": "Flash", "zone": "Sector C3",
             "hits": 3, "sample": 5, "share": 0.6, "sector_cell": [2, 2]},
            {"t_s": 10.0, "ability": "Trap", "zone": "Sector B1",
             "hits": 3, "sample": 5, "share": 0.6, "sector_cell": [1, 0]},
            {"t_s": 20.0, "ability": "Smoke", "zone": "B Site",
             "hits": 3, "sample": 5, "share": 0.6, "sector_cell": None},
        ])
        self.assertTrue(all(isinstance(e["t_s"], float)
                            for e in timeline["events"]))
        self.assertEqual(timeline, replay_timeline(list(reversed(tendencies))))

    def test_clamping_and_inclusive_visibility(self) -> None:
        timeline = replay_timeline([
            tendency("Start", "Sector A1", 0),
            tendency("Middle", "Sector B2", 5),
            tendency("Late", "Sector C3", 200),
        ], duration_s=10)
        events = timeline["events"]
        self.assertEqual([event["t_s"] for event in events], [0.0, 5.0, 10.0])
        self.assertEqual(events_visible_at(timeline, -0.01), [])
        self.assertEqual(events_visible_at(timeline, 0), events[:1])
        self.assertEqual(events_visible_at(timeline, 4.99), events[:1])
        self.assertEqual(events_visible_at(timeline, 5), events[:2])
        self.assertEqual(events_visible_at(timeline, 10), events)
        self.assertEqual(events_visible_at(timeline, 1000), events)

    def test_sector_cell_valid(self) -> None:
        for col, letter in enumerate("ABC"):
            for row in range(3):
                with self.subTest(col=col, row=row):
                    self.assertEqual(sector_cell(f"Sector {letter}{row + 1}"),
                                     (col, row))

    def test_sector_cell_invalid(self) -> None:
        for zone in ("B Site", "", "Sector D1", "Sector A0", "Sector A4",
                     "sector A1", "Sector a1", " Sector A1", "Sector A1 ",
                     "Sector  A1", "Sector A10", "Sector A１", "Sector A1\n"):
            with self.subTest(zone=zone):
                self.assertIsNone(sector_cell(zone))

    def test_empty_tendencies(self) -> None:
        timeline = replay_timeline([])
        self.assertEqual(timeline["events"], [])
        self.assertEqual(events_visible_at(timeline, 0), [])

    def test_invalid_duration(self) -> None:
        for duration in (0, -1, math.inf, -math.inf, math.nan):
            with self.subTest(duration=duration):
                with self.assertRaisesRegex(ValueError, "duration_s"):
                    replay_timeline([], duration_s=duration)

    def test_missing_required_fields(self) -> None:
        for field in ("ability", "zone", "avg_time_s"):
            with self.subTest(field=field):
                item = tendency("Flash", "Sector A1", 5)
                del item[field]
                with self.assertRaisesRegex(ValueError, field):
                    replay_timeline([item])

    def test_invalid_average_time(self) -> None:
        for avg_time in (-1, math.inf, -math.inf, math.nan):
            with self.subTest(avg_time=avg_time):
                with self.assertRaisesRegex(ValueError, "avg_time_s"):
                    replay_timeline([tendency("Flash", "Sector A1", avg_time)])

    def test_non_finite_scrub_time(self) -> None:
        timeline = replay_timeline([tendency("Flash", "Sector A1", 5)])
        for t_s in (math.inf, -math.inf, math.nan):
            with self.subTest(t_s=t_s):
                with self.assertRaisesRegex(ValueError, "t_s"):
                    events_visible_at(timeline, t_s)


if __name__ == "__main__":
    unittest.main()