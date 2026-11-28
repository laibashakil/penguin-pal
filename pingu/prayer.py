"""Prayer times, calculated offline.

The same astronomy as the PrayTimes.org calculator: Fajr and Isha when the sun is a set
angle below the horizon (the angle depends on the calculation method), Dhuhr just after
solar noon, Asr when an object's shadow is 1x (Shafi'i) or 2x (Hanafi) its height plus its
noon shadow, and Maghrib at sunset.
"""
import datetime
import math

from . import config as cfg

# key: (display name, Fajr angle, Isha angle or None, Isha minutes after Maghrib)
METHODS = {
    "mwl": ("Muslim World League", 18.0, 17.0, 0),
    "karachi": ("University of Islamic Sciences, Karachi", 18.0, 18.0, 0),
    "isna": ("Islamic Society of North America", 15.0, 15.0, 0),
    "egypt": ("Egyptian General Authority of Survey", 19.5, 17.5, 0),
    "makkah": ("Umm al-Qura, Makkah", 18.5, None, 90),
    "dubai": ("Dubai", 18.2, 18.2, 0),
    "singapore": ("Singapore, Malaysia, Indonesia", 20.0, 18.0, 0),
    "turkey": ("Diyanet, Turkey", 18.0, 17.0, 0),
}

# A few cities to pick from in Settings: (name, latitude, longitude, method, Hanafi Asr)
CITIES = [
    ("Karachi", 24.8607, 67.0011, "karachi", True),
    ("Lahore", 31.5204, 74.3587, "karachi", True),
    ("Islamabad", 33.6844, 73.0479, "karachi", True),
    ("Peshawar", 34.0151, 71.5249, "karachi", True),
    ("Dhaka", 23.8103, 90.4125, "karachi", True),
    ("Delhi", 28.6139, 77.2090, "karachi", True),
    ("Mumbai", 19.0760, 72.8777, "karachi", True),
    ("Hyderabad (India)", 17.3850, 78.4867, "karachi", True),
    ("Kabul", 34.5553, 69.2075, "karachi", True),
    ("Istanbul", 41.0082, 28.9784, "turkey", True),
    ("Makkah", 21.4225, 39.8262, "makkah", False),
    ("Madinah", 24.5247, 39.5692, "makkah", False),
    ("Riyadh", 24.7136, 46.6753, "makkah", False),
    ("Jeddah", 21.4858, 39.1925, "makkah", False),
    ("Dubai", 25.2048, 55.2708, "dubai", False),
    ("Abu Dhabi", 24.4539, 54.3773, "dubai", False),
    ("Doha", 25.2854, 51.5310, "makkah", False),
    ("Kuwait City", 29.3759, 47.9774, "makkah", False),
    ("Cairo", 30.0444, 31.2357, "egypt", False),
    ("Amman", 31.9454, 35.9284, "mwl", False),
    ("Baghdad", 33.3152, 44.3661, "mwl", False),
    ("Casablanca", 33.5731, -7.5898, "mwl", False),
    ("Lagos", 6.5244, 3.3792, "mwl", False),
    ("Jakarta", -6.2088, 106.8456, "singapore", False),
    ("Kuala Lumpur", 3.1390, 101.6869, "singapore", False),
    ("Singapore", 1.3521, 103.8198, "singapore", False),
    ("London", 51.5074, -0.1278, "mwl", False),
    ("Birmingham", 52.4862, -1.8904, "mwl", False),
    ("Paris", 48.8566, 2.3522, "mwl", False),
    ("Berlin", 52.5200, 13.4050, "mwl", False),
    ("Toronto", 43.6532, -79.3832, "isna", False),
    ("New York", 40.7128, -74.0060, "isna", False),
    ("Chicago", 41.8781, -87.6298, "isna", False),
    ("Houston", 29.7604, -95.3698, "isna", False),
    ("Los Angeles", 34.0522, -118.2437, "isna", False),
    ("Sydney", -33.8688, 151.2093, "mwl", False),
]

RISE_SET_ANGLE = 0.833          # sun's edge touching the horizon, with air refraction
PRAYER_WINDOWS = [("Fajr", "Sunrise"), ("Dhuhr", "Asr"), ("Asr", "Maghrib"),
                  ("Maghrib", "Isha"), ("Isha", None)]   # None = until the next Fajr
TEST_START = None               # set by --test: a pretend prayer starts at this moment
_TIMES_CACHE = {}


def _sin(d): return math.sin(math.radians(d))
def _cos(d): return math.cos(math.radians(d))
def _tan(d): return math.tan(math.radians(d))
def _asin(x): return math.degrees(math.asin(x))
def _acos(x): return math.degrees(math.acos(max(-1.0, min(1.0, x))))
def _atan2(y, x): return math.degrees(math.atan2(y, x))
def _acot(x): return math.degrees(math.atan(1.0 / x))
def _fix(a, b): return a - b * math.floor(a / b)


def _julian(y, m, d):
    if m <= 2:
        y -= 1
        m += 12
    a = math.floor(y / 100)
    b = 2 - a + math.floor(a / 4)
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5


def _sun(jd):
    """Sun's declination and the equation of time for a Julian date."""
    D = jd - 2451545.0
    g = _fix(357.529 + 0.98560028 * D, 360)
    q = _fix(280.459 + 0.98564736 * D, 360)
    L = _fix(q + 1.915 * _sin(g) + 0.020 * _sin(2 * g), 360)
    e = 23.439 - 0.00000036 * D
    ra = _fix(_atan2(_cos(e) * _sin(L), _cos(L)) / 15, 24)
    return _asin(_sin(e) * _sin(L)), q / 15 - ra


def utc_offset(day):
    """Hours from UTC on this date: the setting, or this computer's zone (daylight saving included)."""
    if str(cfg.PRAYER_TZ).lower() != "auto":
        return float(cfg.PRAYER_TZ)
    noon = datetime.datetime(day.year, day.month, day.day, 12)
    return noon.astimezone().utcoffset().total_seconds() / 3600


def prayer_today(now=None):
    """Today's date where the prayers are (matters around midnight)."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if str(cfg.PRAYER_TZ).lower() != "auto":
        return now.astimezone(datetime.timezone(datetime.timedelta(hours=float(cfg.PRAYER_TZ)))).date()
    return now.astimezone().date()


def prayer_times(day):
    """{name: aware datetime} for Fajr, Sunrise, Dhuhr, Asr, Sunset, Maghrib, Isha on a date."""
    lat, lng = cfg.PRAYER_LAT, cfg.PRAYER_LNG
    _, fajr_angle, isha_angle, isha_minutes = METHODS.get(cfg.PRAYER_METHOD, METHODS["mwl"])
    jd = _julian(day.year, day.month, day.day) - lng / (15 * 24)

    def mid_day(t):
        return _fix(12 - _sun(jd + t)[1], 24)

    def angle_time(angle, t, before_noon=False):
        decl = _sun(jd + t)[0]
        h = _acos((-_sin(angle) - _sin(decl) * _sin(lat)) / (_cos(decl) * _cos(lat))) / 15
        return mid_day(t) - h if before_noon else mid_day(t) + h

    def asr_time(factor, t):
        decl = _sun(jd + t)[0]
        return angle_time(-_acot(factor + _tan(abs(lat - decl))), t)

    t = {"Fajr": 5, "Sunrise": 6, "Dhuhr": 12, "Asr": 13, "Sunset": 18, "Isha": 18}
    for _ in range(3):                       # refine: each pass uses the previous answer
        p = {k: v / 24 for k, v in t.items()}
        t = {"Fajr": angle_time(fajr_angle, p["Fajr"], True),
             "Sunrise": angle_time(RISE_SET_ANGLE, p["Sunrise"], True),
             "Dhuhr": mid_day(p["Dhuhr"]),
             "Asr": asr_time(2 if cfg.ASR_HANAFI else 1, p["Asr"]),
             "Sunset": angle_time(RISE_SET_ANGLE, p["Sunset"]),
             "Isha": angle_time(isha_angle, p["Isha"]) if isha_angle else 0}
    if not isha_angle:
        t["Isha"] = t["Sunset"] + isha_minutes / 60
    _adjust_high_latitudes(t, fajr_angle, isha_angle)
    t["Maghrib"] = t["Sunset"]
    tz = utc_offset(day)
    base = datetime.datetime(day.year, day.month, day.day, tzinfo=datetime.timezone(datetime.timedelta(hours=tz)))
    out = {}
    for k, h in t.items():
        minutes = round((h + tz - lng / 15) * 60) + cfg.PRAYER_OFFSETS.get(k, 0)
        out[k] = base + datetime.timedelta(minutes=minutes)
    return out


def _adjust_high_latitudes(t, fajr_angle, isha_angle):
    """Far from the equator in summer the sun never gets 18° below the horizon, so Fajr/Isha
    don't exist by angle. Like PrayTimes.org's "angle based" rule, cap them at a share of the
    night (angle / 60 of it) measured from sunrise / sunset."""
    night = _fix(t["Sunrise"] - t["Sunset"], 24)
    portion = fajr_angle / 60 * night
    if _fix(t["Sunrise"] - t["Fajr"], 24) > portion:
        t["Fajr"] = t["Sunrise"] - portion
    if isha_angle:
        portion = isha_angle / 60 * night
        if _fix(t["Isha"] - t["Sunset"], 24) > portion:
            t["Isha"] = t["Sunset"] + portion


def clear_cache():
    _TIMES_CACHE.clear()


def day_times(day):
    if day not in _TIMES_CACHE:
        _TIMES_CACHE[day] = prayer_times(day)
    return _TIMES_CACHE[day]


def prayer_windows(day):
    """[(label, key, start, end), ...] for each of the 5 prayers starting on this date."""
    t, nxt = day_times(day), day_times(day + datetime.timedelta(days=1))
    out = []
    for name, end_name in PRAYER_WINDOWS:
        label = "Jummah" if name == "Dhuhr" and day.weekday() == 4 else name
        out.append((label, "%s %s" % (day.isoformat(), name), t[name], t[end_name] if end_name else nxt["Fajr"]))
    return out


def start_test_prayer(seconds=20):
    global TEST_START
    TEST_START = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=seconds)


def current_prayer(now=None):
    """The prayer whose time is running right now, or None (e.g. between sunrise and Dhuhr)."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    d = prayer_today(now)
    if cfg.TEST_MODE and TEST_START:
        end = TEST_START + datetime.timedelta(minutes=25)
        if TEST_START <= now < end:
            return ("Test prayer", "%s Test %s" % (d.isoformat(), TEST_START.strftime("%H%M%S")),
                    TEST_START, end)
    for day in (d - datetime.timedelta(days=1), d):     # last night's Isha runs past midnight
        for w in prayer_windows(day):
            if w[2] <= now < w[3]:
                return w
    return None


def next_prayer(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    d = prayer_today(now)
    for day in (d, d + datetime.timedelta(days=1)):
        for w in prayer_windows(day):
            if w[2] > now:
                return w
    return None


def clock(dt):
    """5:31 style time in this computer's own time zone."""
    dt = dt.astimezone()
    return "%d:%02d" % (dt.hour % 12 or 12, dt.minute)
