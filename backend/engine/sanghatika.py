"""Sanghatika & 16th Sanghatika Nakshatra (27-nakshatra and 28-nakshatra methods kept strictly separate)."""

from __future__ import annotations

import calendar
import math
from datetime import datetime, timedelta
from typing import Any

import pytz
import swisseph as swe

from .constants import NAKSHATRAS_27, NAKSHATRAS_28
from .ephemeris import datetime_to_jd

# Traditional Abhijit span: 276°40' to 280°53'20" (Sidereal)
ABHIJIT_START = 276.0 + 40.0 / 60.0
ABHIJIT_END = 280.0 + 53.0 / 60.0 + 20.0 / 3600.0


def _moon_sidereal_lon(dt_utc: datetime) -> float:
    jd = datetime_to_jd(dt_utc)
    res, _ = swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)
    return res[0] % 360.0


def _nak27_index(lon: float) -> int:
    return int(math.floor((lon % 360.0) / (360.0 / 27.0)))  # 0..26


def _nak28_index(lon: float) -> int:
    """28-nakshatra index (0..27) using traditional Abhijit span."""
    lon = lon % 360.0
    if ABHIJIT_START <= lon < ABHIJIT_END:
        return 21  # Abhijit (index 21 in 0-based NAKSHATRAS_28)
    idx27 = _nak27_index(lon)
    if idx27 <= 20:
        return idx27
    return idx27 + 1


def _find_monthly_nakshatra_intervals(
    year: int,
    month: int,
    tz_name: str,
    target_idx: int,
    use_28: bool = False,
) -> list[dict[str, str]]:
    """Find Moon entry/exit intervals for target_idx in the given month/year in local timezone."""
    tz = pytz.timezone(tz_name)
    days_in_month = calendar.monthrange(year, month)[1]
    start_local = tz.localize(datetime(year, month, 1, 0, 0, 0))
    end_local = tz.localize(datetime(year, month, days_in_month, 23, 59, 59))

    step = timedelta(minutes=30)
    curr = start_local
    intervals: list[dict[str, str]] = []
    in_target = False
    entry_dt: datetime | None = None

    idx_fn = _nak28_index if use_28 else _nak27_index

    while curr <= end_local:
        lon = _moon_sidereal_lon(curr.astimezone(pytz.UTC))
        is_match = (idx_fn(lon) == target_idx)
        if is_match and not in_target:
            in_target = True
            entry_dt = curr
        elif not is_match and in_target:
            in_target = False
            intervals.append({
                "entry": entry_dt.strftime("%Y-%m-%d %H:%M %Z") if entry_dt else "",
                "exit": curr.strftime("%Y-%m-%d %H:%M %Z"),
            })
            entry_dt = None
        curr += step

    if in_target and entry_dt is not None:
        intervals.append({
            "entry": entry_dt.strftime("%Y-%m-%d %H:%M %Z"),
            "exit": end_local.strftime("%Y-%m-%d %H:%M %Z") + " (माह के अंत तक)",
        })

    return intervals


def compute_sanghatika(
    moon_lon: float,
    report_year: int,
    report_month: int,
    tz_name: str,
) -> dict[str, Any]:
    """Compute 16th Sanghatika Nakshatra under both 27-nakshatra and 28-nakshatra methods."""
    # Method A: 27-Nakshatra Cycle (excluding Abhijit)
    birth_idx_27 = _nak27_index(moon_lon)  # 0..26
    sanghatika_idx_27 = (birth_idx_27 + 15) % 27  # 16th counting birth as 1
    birth_nak_27 = NAKSHATRAS_27[birth_idx_27]
    sanghatika_nak_27 = NAKSHATRAS_27[sanghatika_idx_27]
    intervals_27 = _find_monthly_nakshatra_intervals(
        report_year, report_month, tz_name, sanghatika_idx_27, use_28=False
    )

    # Method B: 28-Nakshatra Cycle (including Abhijit)
    birth_idx_28 = _nak28_index(moon_lon)  # 0..27
    sanghatika_idx_28 = (birth_idx_28 + 15) % 28  # 16th counting birth as 1
    birth_nak_28 = NAKSHATRAS_28[birth_idx_28]
    sanghatika_nak_28 = NAKSHATRAS_28[sanghatika_idx_28]
    intervals_28 = _find_monthly_nakshatra_intervals(
        report_year, report_month, tz_name, sanghatika_idx_28, use_28=True
    )

    return {
        "method_27": {
            "includes_abhijit": False,
            "birth_nakshatra": birth_nak_27,
            "sanghatika_16th": sanghatika_nak_27,
            "monthly_moon_transits": intervals_27,
        },
        "method_28": {
            "includes_abhijit": True,
            "abhijit_span_note": "पारंपरिक खगोलीय सीमा (276°40'–280°53'20\")",
            "birth_nakshatra": birth_nak_28,
            "sanghatika_16th": sanghatika_nak_28,
            "monthly_moon_transits": intervals_28,
        },
    }
