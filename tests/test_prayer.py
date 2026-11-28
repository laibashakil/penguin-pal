import datetime
import json
import os
import unittest

from helpers import ROOT, cfg  # noqa: F401  (sets up the fake home first)

from pingu import prayer

UTC = datetime.timezone.utc


def use(**settings):
    cfg.apply(settings)
    prayer.clear_cache()


class KarachiRegression(unittest.TestCase):
    """The original single-file Pingu's Karachi times, recorded before the refactor."""

    def test_same_times_as_before(self):
        with open(os.path.join(ROOT, "tests", "data", "karachi_times.json")) as f:
            expected = json.load(f)
        use(prayer_lat=24.8607, prayer_lng=67.0011, prayer_tz=5, prayer_method="karachi", asr_hanafi=True)
        pk = datetime.timezone(datetime.timedelta(hours=5))
        for day, times in expected.items():
            got = prayer.prayer_times(datetime.date.fromisoformat(day))
            for name, hhmm in times.items():
                self.assertEqual(got[name].astimezone(pk).strftime("%H:%M"), hhmm, (day, name))


class AllCitiesAndMethods(unittest.TestCase):
    def test_order_is_always_right(self):
        for name, lat, lng, method, hanafi in prayer.CITIES:
            use(prayer_lat=lat, prayer_lng=lng, prayer_method=method, asr_hanafi=hanafi, prayer_tz="auto")
            for day in (datetime.date(2026, 1, 10), datetime.date(2026, 6, 21), datetime.date(2026, 11, 28)):
                t = prayer.prayer_times(day)
                order = [t[k] for k in ("Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha")]
                self.assertEqual(order, sorted(order), (name, day))

    def test_hanafi_asr_is_later(self):
        day = datetime.date(2026, 3, 1)
        use(prayer_lat=24.86, prayer_lng=67.0, asr_hanafi=False)
        shafii = prayer.prayer_times(day)["Asr"]
        use(prayer_lat=24.86, prayer_lng=67.0, asr_hanafi=True)
        self.assertGreater(prayer.prayer_times(day)["Asr"], shafii)

    def test_makkah_isha_is_90_minutes_after_maghrib(self):
        use(prayer_lat=21.4225, prayer_lng=39.8262, prayer_method="makkah", prayer_tz=3)
        t = prayer.prayer_times(datetime.date(2026, 5, 1))
        self.assertAlmostEqual((t["Isha"] - t["Maghrib"]).total_seconds() / 60, 90, delta=1)

    def test_high_latitude_summer_still_has_isha_and_fajr(self):
        # London in June: the sun never reaches 18 degrees below the horizon
        for lat, lng, tz in ((51.5074, -0.1278, 1), (52.52, 13.405, 2)):
            use(prayer_lat=lat, prayer_lng=lng, prayer_tz=tz, prayer_method="mwl")
            day = datetime.date(2026, 6, 21)
            t, nxt = prayer.prayer_times(day), prayer.prayer_times(day + datetime.timedelta(days=1))
            self.assertGreater(t["Isha"], t["Maghrib"] + datetime.timedelta(minutes=60))
            self.assertGreater(nxt["Fajr"] - t["Isha"], datetime.timedelta(hours=2))
            self.assertLess(nxt["Fajr"], nxt["Sunrise"])

    def test_offsets_nudge_times(self):
        day = datetime.date(2026, 5, 1)
        use(prayer_tz=3)
        plain = prayer.prayer_times(day)["Maghrib"]
        use(prayer_tz=3, prayer_offsets={"Maghrib": 2})
        self.assertEqual(prayer.prayer_times(day)["Maghrib"] - plain, datetime.timedelta(minutes=2))


class Windows(unittest.TestCase):
    def setUp(self):
        use(prayer_lat=24.8607, prayer_lng=67.0011, prayer_tz=5, prayer_method="karachi", asr_hanafi=True)

    def test_current_and_next(self):
        day = datetime.date(2026, 11, 28)
        t = prayer.day_times(day)
        mid_asr = t["Asr"] + (t["Maghrib"] - t["Asr"]) / 2
        cur = prayer.current_prayer(mid_asr.astimezone(UTC))
        self.assertEqual(cur[0], "Asr")
        self.assertEqual(cur[3], t["Maghrib"])
        self.assertEqual(prayer.next_prayer(mid_asr.astimezone(UTC))[0], "Maghrib")

    def test_no_prayer_between_sunrise_and_dhuhr(self):
        t = prayer.day_times(datetime.date(2026, 11, 28))
        self.assertIsNone(prayer.current_prayer(t["Sunrise"] + datetime.timedelta(minutes=30)))

    def test_isha_runs_past_midnight(self):
        night = datetime.datetime(2026, 11, 29, 0, 30, tzinfo=datetime.timezone(datetime.timedelta(hours=5)))
        self.assertEqual(prayer.current_prayer(night.astimezone(UTC))[0], "Isha")

    def test_friday_dhuhr_is_jummah(self):
        friday = datetime.date(2026, 11, 27)
        self.assertEqual(prayer.prayer_windows(friday)[1][0], "Jummah")

    def test_auto_timezone_uses_this_computer(self):
        use(prayer_tz="auto")
        day = datetime.date(2026, 7, 1)
        expected = datetime.datetime(2026, 7, 1, 12).astimezone().utcoffset().total_seconds() / 3600
        self.assertEqual(prayer.utc_offset(day), expected)


if __name__ == "__main__":
    unittest.main()
