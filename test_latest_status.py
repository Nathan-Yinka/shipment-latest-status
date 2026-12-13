import random
import unittest
from datetime import datetime

from latest_status import ScanEvent, latest_status


def at(hhmm: str) -> datetime:
    return datetime.strptime(f"2026-12-09 {hhmm}", "%Y-%m-%d %H:%M")


EXAMPLE = [
    ScanEvent("e1", "S1", "picked_up", at("09:00")),
    ScanEvent("e2", "S1", "in_transit", at("11:00")),
    ScanEvent("e2", "S1", "in_transit", at("11:00")),  # duplicate
    ScanEvent("e3", "S2", "picked_up", at("10:00")),
    ScanEvent("e4", "S1", "delivered", at("15:00")),
]


class LatestStatusTest(unittest.TestCase):
    def test_example_from_the_task(self):
        self.assertEqual(latest_status(EXAMPLE), {"S1": "delivered", "S2": "picked_up"})

    def test_any_input_order_gives_the_same_answer(self):
        rng = random.Random(7)
        for _ in range(50):
            shuffled = EXAMPLE[:]
            rng.shuffle(shuffled)
            self.assertEqual(latest_status(shuffled), {"S1": "delivered", "S2": "picked_up"})

    def test_late_arriving_older_event_does_not_overwrite(self):
        events = [
            ScanEvent("e2", "S1", "delivered", at("15:00")),
            ScanEvent("e1", "S1", "in_transit", at("11:00")),
        ]
        self.assertEqual(latest_status(events), {"S1": "delivered"})

    def test_same_timestamp_prefers_later_lifecycle_status(self):
        events = [
            ScanEvent("e2", "S1", "delivered", at("11:00")),
            ScanEvent("e1", "S1", "in_transit", at("11:00")),
        ]
        self.assertEqual(latest_status(events), {"S1": "delivered"})
        self.assertEqual(latest_status(events[::-1]), {"S1": "delivered"})

    def test_matches_sort_based_reference_on_random_data(self):
        rng = random.Random(42)
        statuses = ["picked_up", "in_transit", "out_for_delivery", "delivered"]
        for _ in range(200):
            unique = [
                ScanEvent(f"e{i}", f"S{rng.randint(1, 5)}", rng.choice(statuses), at(f"{rng.randint(0, 23):02d}:00"))
                for i in range(rng.randint(1, 30))
            ]
            events = unique + rng.choices(unique, k=rng.randint(0, 10))  # add duplicates
            rng.shuffle(events)

            # Slow but obvious reference: drop duplicates, sort oldest to newest
            # with the same tie-break, and let later events overwrite earlier ones.
            expected = {}
            for event in sorted(set(events), key=lambda e: (e.time, statuses.index(e.status), e.event_id)):
                expected[event.shipment_id] = event.status

            self.assertEqual(latest_status(events), expected)

    def test_unknown_status_is_still_returned(self):
        events = [ScanEvent("e1", "S1", "held_at_customs", at("09:00"))]
        self.assertEqual(latest_status(events), {"S1": "held_at_customs"})

    def test_empty_input(self):
        self.assertEqual(latest_status([]), {})


if __name__ == "__main__":
    unittest.main()
