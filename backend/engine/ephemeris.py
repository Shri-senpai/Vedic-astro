"""Deterministic Swiss Ephemeris calculations (Nirayana, Lahiri Ayanamsa, Mean Node, Whole Sign)."""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any

import pytz
import swisseph as swe
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder

from .constants import (
    DEBILITATION_SIGNS,
    EXALTATION_SIGNS,
    NAKSHATRAS_27,
    PLANET_ABBR_HI,
    PLANET_LORDSHIPS,
    PLANET_NAMES_HI,
    SIGNS,
)

# Set Lahiri Ayanamsa globally
swe.set_sid_mode(swe.SIDM_LAHIRI)

_TF = TimezoneFinder()
_GEOLOCATOR = Nominatim(user_agent="vedic_astrology_monthly_report_v1")

# Fallback coordinates for common cities when offline or rate-limited
CITY_FALLBACKS: dict[str, tuple[float, float, str]] = {
    "new delhi": (28.6139, 77.2090, "Asia/Kolkata"),
    "delhi": (28.6139, 77.2090, "Asia/Kolkata"),
    "mumbai": (19.0760, 72.8777, "Asia/Kolkata"),
    "bengaluru": (12.9716, 77.5946, "Asia/Kolkata"),
    "bangalore": (12.9716, 77.5946, "Asia/Kolkata"),
    "kolkata": (22.5726, 88.3639, "Asia/Kolkata"),
    "chennai": (13.0827, 80.2707, "Asia/Kolkata"),
    "hyderabad": (17.3850, 78.4867, "Asia/Kolkata"),
    "jaipur": (26.9124, 75.7873, "Asia/Kolkata"),
    "varanasi": (25.3176, 82.9739, "Asia/Kolkata"),
    "lucknow": (26.8467, 80.9462, "Asia/Kolkata"),
    "pune": (18.5204, 73.8567, "Asia/Kolkata"),
    "ahmedabad": (23.0225, 72.5714, "Asia/Kolkata"),
    "london": (51.5074, -0.1278, "Europe/London"),
    "new york": (40.7128, -74.0060, "America/New_York"),
    "san francisco": (37.7749, -122.4194, "America/Los_Angeles"),
    "tokyo": (35.6762, 139.6503, "Asia/Tokyo"),
}

PLANET_IDS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mars": swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus": swe.VENUS,
    "Saturn": swe.SATURN,
    "Rahu": swe.MEAN_NODE,
}

COMBUST_ORBS = {
    "Moon": 12.0,
    "Mars": 17.0,
    "Mercury": 14.0,
    "Jupiter": 11.0,
    "Venus": 10.0,
    "Saturn": 15.0,
}


def resolve_location(place_name: str, dt_naive: datetime) -> dict[str, Any]:
    """Geocode place_name and resolve timezone, UTC offset, and DST status at dt_naive."""
    key = place_name.strip().lower()
    lat, lon, tz_name = None, None, None

    for city, coords in CITY_FALLBACKS.items():
        if city in key:
            lat, lon, tz_name = coords
            break

    if lat is None:
        try:
            loc = _GEOLOCATOR.geocode(place_name, timeout=5)
            if loc:
                lat, lon = float(loc.latitude), float(loc.longitude)
                tz_name = _TF.timezone_at(lat=lat, lng=lon) or "UTC"
        except Exception:
            pass

    if lat is None:
        # Default fallback if geocoding fails completely
        lat, lon, tz_name = 28.6139, 77.2090, "Asia/Kolkata"
        geocoded_fallback = True
    else:
        geocoded_fallback = False

    tz = pytz.timezone(tz_name)
    dt_local = tz.localize(dt_naive, is_dst=None)
    utc_offset_sec = dt_local.utcoffset().total_seconds()
    utc_offset_hours = utc_offset_sec / 3600.0
    is_dst = bool(dt_local.dst() and dt_local.dst().total_seconds() != 0)
    dt_utc = dt_local.astimezone(pytz.UTC)

    return {
        "place": place_name,
        "latitude": round(lat, 4),
        "longitude": round(lon, 4),
        "timezone": tz_name,
        "utc_offset_hours": utc_offset_hours,
        "is_dst": is_dst,
        "dt_local_iso": dt_local.isoformat(),
        "dt_utc_iso": dt_utc.isoformat(),
        "dt_utc": dt_utc,
        "geocoded_fallback": geocoded_fallback,
    }


def datetime_to_jd(dt_utc: datetime) -> float:
    """Convert UTC datetime to Julian Day (UT)."""
    hour_dec = dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
    return swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, hour_dec)


def format_dms(deg_in_sign: float) -> str:
    """Format degree within sign as DD°MM'SS\"."""
    d = int(deg_in_sign)
    m_float = (deg_in_sign - d) * 60.0
    m = int(m_float)
    s = int(round((m_float - m) * 60.0))
    if s == 60:
        s = 0
        m += 1
    if m == 60:
        m = 0
        d += 1
    return f"{d:02d}°{m:02d}'{s:02d}\""


def get_nakshatra_info(lon: float) -> dict[str, Any]:
    """Return 27-nakshatra index (1..27), name, lord, and pada (1..4) for sidereal longitude."""
    lon = lon % 360.0
    nak_span = 360.0 / 27.0  # 13°20'
    nak_idx = int(math.floor(lon / nak_span))  # 0..26
    deg_in_nak = lon - nak_idx * nak_span
    pada = int(math.floor(deg_in_nak / (nak_span / 4.0))) + 1
    nak = NAKSHATRAS_27[nak_idx]
    return {
        "index": nak["index"],
        "en": nak["en"],
        "hi": nak["hi"],
        "lord": nak["lord"],
        "pada": pada,
    }


def compute_divisional_sign(lon: float, division: int) -> int:
    """Compute divisional chart sign index (1..12) using standard Parashari rules."""
    lon = lon % 360.0
    sign_idx = int(math.floor(lon / 30.0)) + 1  # 1..12
    deg = lon % 30.0

    if division == 1:
        return sign_idx
    if division == 2:  # Hora
        part = 0 if deg < 15.0 else 1
        is_odd = (sign_idx % 2 == 1)
        if is_odd:
            return 5 if part == 0 else 4  # Sun (Leo=5), Moon (Cancer=4)
        return 4 if part == 0 else 5
    if division == 3:  # Drekkana
        part = int(math.floor(deg / 10.0))
        return ((sign_idx - 1 + part * 4) % 12) + 1
    if division == 4:  # Chaturthamsha
        part = int(math.floor(deg / 7.5))
        return ((sign_idx - 1 + part * 3) % 12) + 1
    if division == 7:  # Saptamsha
        part = int(math.floor(deg / (30.0 / 7.0)))
        start = sign_idx if (sign_idx % 2 == 1) else ((sign_idx + 5) % 12) + 1
        return ((start - 1 + part) % 12) + 1
    if division == 9:  # Navamsha
        part = int(math.floor(deg / (30.0 / 9.0)))
        element = (sign_idx - 1) % 4  # 0:Fire, 1:Earth, 2:Air, 3:Water
        starts = {0: 1, 1: 10, 2: 7, 3: 4}
        return ((starts[element] - 1 + part) % 12) + 1
    if division == 10:  # Dashamsha
        part = int(math.floor(deg / 3.0))
        start = sign_idx if (sign_idx % 2 == 1) else ((sign_idx + 8) % 12) + 1
        return ((start - 1 + part) % 12) + 1
    if division == 12:  # Dwadashamsha
        part = int(math.floor(deg / 2.5))
        return ((sign_idx - 1 + part) % 12) + 1
    if division == 16:  # Shodashamsha
        part = int(math.floor(deg / (30.0 / 16.0)))
        nature = (sign_idx - 1) % 3  # 0:Movable, 1:Fixed, 2:Dual
        starts = {0: 1, 1: 5, 2: 9}
        return ((starts[nature] - 1 + part) % 12) + 1
    if division == 20:  # Vimshamsha
        part = int(math.floor(deg / 1.5))
        nature = (sign_idx - 1) % 3
        starts = {0: 1, 1: 9, 2: 5}
        return ((starts[nature] - 1 + part) % 12) + 1
    if division == 24:  # Chaturvimshamsha
        part = int(math.floor(deg / 1.25))
        start = 5 if (sign_idx % 2 == 1) else 4
        return ((start - 1 + part) % 12) + 1
    if division == 30:  # Trimshamsha
        is_odd = (sign_idx % 2 == 1)
        if is_odd:
            if deg < 5: return 1
            if deg < 10: return 11
            if deg < 18: return 9
            if deg < 25: return 3
            return 7
        else:
            if deg < 5: return 2
            if deg < 12: return 6
            if deg < 20: return 12
            if deg < 25: return 10
            return 8
    if division == 60:  # Shashtiamsha
        part = int(math.floor(deg / 0.5))
        return ((sign_idx - 1 + part) % 12) + 1

    return sign_idx


def _dignity(planet: str, sign_idx: int) -> str:
    if planet == "Ascendant":
        return "लग्न"
    if EXALTATION_SIGNS.get(planet) == sign_idx:
        return "उच्च (Exalted)"
    if DEBILITATION_SIGNS.get(planet) == sign_idx:
        return "नीच (Debilitated)"
    if sign_idx in PLANET_LORDSHIPS.get(planet, []):
        return "स्वगृही (Own)"
    return "सामान्य (Neutral)"


def compute_natal_chart(dt_utc: datetime, lat: float, lon: float) -> dict[str, Any]:
    """Compute D1, D9, and divisional charts using Swiss Ephemeris (Lahiri, Mean Node, Whole Sign)."""
    jd = datetime_to_jd(dt_utc)
    ayanamsa = swe.get_ayanamsa_ut(jd)
    flags = swe.FLG_SIDEREAL | swe.FLG_SPEED

    # Ascendant via houses_ex with SIDEREAL flag
    cusps, ascmc = swe.houses_ex(jd, lat, lon, b"W", flags)
    asc_lon = ascmc[0] % 360.0
    asc_sign = int(math.floor(asc_lon / 30.0)) + 1

    bodies: dict[str, dict[str, Any]] = {}

    def _build_body(name: str, sid_lon: float, speed: float, sun_lon: float | None = None) -> dict[str, Any]:
        sid_lon = sid_lon % 360.0
        sign_idx = int(math.floor(sid_lon / 30.0)) + 1
        deg_in_sign = sid_lon % 30.0
        house = ((sign_idx - asc_sign) % 12) + 1
        nak = get_nakshatra_info(sid_lon)
        d9_sign = compute_divisional_sign(sid_lon, 9)
        is_retro = (speed < 0) if name not in ("Ascendant", "Sun", "Moon", "Rahu", "Ketu") else (name in ("Rahu", "Ketu"))
        is_combust = False
        if sun_lon is not None and name in COMBUST_ORBS:
            diff = abs(sid_lon - sun_lon)
            if diff > 180.0:
                diff = 360.0 - diff
            is_combust = diff <= COMBUST_ORBS[name]

        return {
            "name": name,
            "name_hi": PLANET_NAMES_HI[name],
            "abbr_hi": PLANET_ABBR_HI[name],
            "longitude": round(sid_lon, 6),
            "sign_index": sign_idx,
            "sign_en": SIGNS[sign_idx - 1]["en"],
            "sign_hi": SIGNS[sign_idx - 1]["hi"],
            "sign_nature": SIGNS[sign_idx - 1]["nature"],
            "sign_element": SIGNS[sign_idx - 1]["element"],
            "deg_in_sign": round(deg_in_sign, 6),
            "dms": format_dms(deg_in_sign),
            "house": house,
            "nakshatra": nak,
            "d9_sign_index": d9_sign,
            "d9_sign_hi": SIGNS[d9_sign - 1]["hi"],
            "vargottama": (sign_idx == d9_sign),
            "retrograde": is_retro,
            "combust": is_combust,
            "dignity": _dignity(name, sign_idx),
            "speed": round(speed, 4),
        }

    bodies["Ascendant"] = _build_body("Ascendant", asc_lon, 0.0)

    sun_lon = None
    for pname, pid in PLANET_IDS.items():
        res, _ = swe.calc_ut(jd, pid, flags)
        p_lon = res[0] % 360.0
        p_spd = res[3]
        if pname == "Sun":
            sun_lon = p_lon
        bodies[pname] = _build_body(pname, p_lon, p_spd, sun_lon if pname != "Sun" else None)

    # Ketu = Rahu + 180
    rahu_lon = bodies["Rahu"]["longitude"]
    ketu_lon = (rahu_lon + 180.0) % 360.0
    bodies["Ketu"] = _build_body("Ketu", ketu_lon, bodies["Rahu"]["speed"])

    # Compute D9 houses relative to D9 Ascendant
    d9_asc_sign = bodies["Ascendant"]["d9_sign_index"]
    for b in bodies.values():
        b["d9_house"] = ((b["d9_sign_index"] - d9_asc_sign) % 12) + 1

    # Compute additional divisional charts (D2, D3, D4, D7, D10, D12, D16, D20, D24, D30, D60)
    divisional_charts: dict[str, dict[str, Any]] = {}
    for div in [2, 3, 4, 7, 10, 12, 16, 20, 24, 30, 60]:
        d_asc = compute_divisional_sign(asc_lon, div)
        d_planets = {}
        for pname, b in bodies.items():
            s_idx = compute_divisional_sign(b["longitude"], div)
            d_planets[pname] = {
                "sign_index": s_idx,
                "sign_hi": SIGNS[s_idx - 1]["hi"],
                "house": ((s_idx - d_asc) % 12) + 1,
            }
        divisional_charts[f"D{div}"] = {
            "asc_sign_index": d_asc,
            "asc_sign_hi": SIGNS[d_asc - 1]["hi"],
            "planets": d_planets,
        }

    return {
        "julian_day": round(jd, 6),
        "ayanamsa_lahiri": round(ayanamsa, 6),
        "ascendant_sign": asc_sign,
        "bodies": bodies,
        "divisional_charts": divisional_charts,
    }
