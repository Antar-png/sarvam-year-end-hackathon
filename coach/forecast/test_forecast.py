"""Free tests for the forecast."""
import tempfile
import unittest
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from coach.forecast.command import as_text
from coach.forecast.predict import predict, read_days
from coach.shared.logs import LogStore

TODAY = date(2026, 12, 26)


class ForecastTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.store = LogStore(self.folder / "calls.db")

    def add(self, days_ago, cost, app="shop", hour="06:00"):
        self.store.add_api(app=app, status=200, time=f"{TODAY - timedelta(days_ago)}T{hour}:00+00:00",
                           cost=None if cost is None else Decimal(cost))

    def predict(self, app="shop"):
        return predict(app, self.store, TODAY)

    def test_a_steady_app_and_today_is_left_out(self):
        for n in range(1, 8):
            self.add(n, "2")
        self.add(0, "100")
        self.add(1, "100", hour="20:00")  # already today in India
        result = self.predict()
        self.assertEqual((result["low"], result["cost"], result["high"]), (14, 14, 14))
        self.assertEqual((result["from"], result["to"]), ("2026-12-26", "2027-01-01"))
        self.assertIsNone(result["check"])
        self.assertEqual({k: v for k, v in self.store.forecast("shop").items() if k != "made"}, result)

    def test_quiet_days_count_as_zero_and_the_range_stops_at_zero(self):
        self.add(7, "7")
        self.add(1, "7")
        result = self.predict()
        self.assertEqual((result["low"], result["cost"]), (0, 14))
        self.assertGreater(result["high"], 14)

    def test_it_checks_itself_on_the_last_week(self):
        for n in range(1, 15):
            self.add(n, "3" if n <= 7 else "2")
        result = self.predict()
        self.assertEqual(result["check"], {"low": 14, "predicted": 14, "high": 14, "real": 21, "in_range": False})
        self.assertIn("OUTSIDE its range", as_text("shop", result, TODAY))

    def test_waste_and_unknown_prices(self):
        for n in range(1, 8):
            self.add(n, "2")
        self.add(1, None)
        self.assertIsNone(self.predict()["if_fixed"])
        self.store.save_waste("shop", [{"call": 1, "kind": "repeat", "saving": Decimal("3.5"), "sure": 1}],
                              {"calls": 8, "checked": 8, "left": 0, "spent": 14})
        self.assertIsNone(self.store.forecast("shop"))  # it was made before the waste was known
        result = self.predict()
        self.assertEqual((result["if_fixed"], result["calls_with_unknown_cost"]), (10.5, 1))

    def test_typed_days_win_but_never_hide_another_app(self):
        for n in range(1, 8):
            self.add(n, "1")
            self.add(n, "5", app="other")
        self.store.save_typed_days("shop", {TODAY - timedelta(n): Decimal(2) for n in range(1, 9)})
        self.assertEqual(self.predict()["cost"], 14)
        self.assertEqual(self.predict("other")["cost"], 35)
        self.assertEqual(self.predict(None)["cost"], 49)
        self.assertEqual(sum(d["typed_in"] for d in self.predict()["days"]), 8)

    def test_too_few_days_and_old_data(self):
        self.add(3, "1")
        with self.assertRaisesRegex(ValueError, "needs 7 full days, and there are 1"):
            self.predict()
        for n in range(4, 11):
            self.add(n, "1")
        self.assertIn("newest full day with data is 2026-12-23", as_text("shop", self.predict(), TODAY))

    def test_reading_a_file(self):
        path = self.folder / "days.csv"
        path.write_text("\ufeffday,cost\n# note\n2026-12-01, 4.50\n\n2026-12-02,0\n", encoding="utf-8")
        self.assertEqual(read_days(path, TODAY), {date(2026, 12, 1): Decimal("4.50"), date(2026, 12, 2): 0})
        for bad in ("2026-12-01", "2026-12-01,-1", "2026-12-01,nan", "1/12/2026,4", "2026-12-26,4",
                    "2026-12-01,1\n2026-12-01,2", "2026-12-01,1,200", "", "2026-12-01,₹4"):
            path.write_text(bad, encoding="utf-8")
            with self.assertRaises(ValueError, msg=bad):
                read_days(path, TODAY)


if __name__ == "__main__":
    unittest.main()
