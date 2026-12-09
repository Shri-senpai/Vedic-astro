"""Monthly Planetary Transits and Daily Navatara Analysis (no percentage scores)."""

from __future__ import annotations

import calendar
import math
from datetime import datetime, timedelta
from typing import Any

import pytz
import swisseph as swe

from .constants import NAKSHATRAS_27, NAVA_TARAS, PLANET_NAMES_HI, SIGNS
from .ephemeris import PLANET_IDS, datetime_to_jd, get_nakshatra_info


def compute_monthly_transits(
    natal_bodies: dict[str, dict[str, Any]],
    report_year: int,
    report_month: int,
    tz_name: str,
) -> list[dict[str, Any]]:
    """Compute monthly transits for all 9 planets (Sun through Ketu)."""
    tz = pytz.timezone(tz_name)
    days_in_month = calendar.monthrange(report_year, report_month)[1]
    start_local = tz.localize(datetime(report_year, report_month, 1, 0, 0, 0))
    end_local = tz.localize(datetime(report_year, report_month, days_in_month, 23, 59, 59))

    asc_sign = natal_bodies["Ascendant"]["sign_index"]
    moon_sign = natal_bodies["Moon"]["sign_index"]

    flags = swe.FLG_SIDEREAL | swe.FLG_SPEED
    transits = []

    all_planets = list(PLANET_IDS.keys()) + ["Ketu"]
    for pname in all_planets:
        def _pos(dt_loc: datetime) -> tuple[float, float]:
            jd = datetime_to_jd(dt_loc.astimezone(pytz.UTC))
            if pname == "Ketu":
                res, _ = swe.calc_ut(jd, swe.MEAN_NODE, flags)
                return (res[0] + 180.0) % 360.0, res[3]
            res, _ = swe.calc_ut(jd, PLANET_IDS[pname], flags)
            return res[0] % 360.0, res[3]

        lon_start, spd_start = _pos(start_local)
        lon_end, spd_end = _pos(end_local)

        sign_start = int(math.floor(lon_start / 30.0)) + 1
        sign_end = int(math.floor(lon_end / 30.0)) + 1

        # Detect sign changes day-by-day (except Moon which changes every ~2.25 days)
        sign_changes = []
        if pname != "Moon":
            prev_sign = sign_start
            for d in range(1, days_in_month + 1):
                dt_d = tz.localize(datetime(report_year, report_month, d, 12, 0, 0))
                lon_d, _ = _pos(dt_d)
                s_d = int(math.floor(lon_d / 30.0)) + 1
                if s_d != prev_sign:
                    sign_changes.append(f"{dt_d.strftime('%Y-%m-%d')} ({SIGNS[prev_sign-1]['hi']} → {SIGNS[s_d-1]['hi']})")
                    prev_sign = s_d

        retro_status = "वक्री" if (spd_start < 0 or pname in ("Rahu", "Ketu")) else "मार्गी"
        if pname not in ("Sun", "Moon", "Rahu", "Ketu") and (spd_start < 0) != (spd_end < 0):
            retro_status = "वक्री/मार्गी परिवर्तन"

        nak_start = get_nakshatra_info(lon_start)
        transits.append({
            "planet": pname,
            "planet_hi": PLANET_NAMES_HI[pname],
            "start_sign_hi": SIGNS[sign_start - 1]["hi"],
            "end_sign_hi": SIGNS[sign_end - 1]["hi"],
            "nakshatra_start_hi": f"{nak_start['hi']} (चरण {nak_start['pada']})",
            "house_from_lagna": ((sign_start - asc_sign) % 12) + 1,
            "house_from_moon": ((sign_start - moon_sign) % 12) + 1,
            "retrograde_status": retro_status,
            "sign_changes": sign_changes,
        })

    return transits


def _task_suitability(tara_idx: int, nak_idx_27: int) -> dict[str, str]:
    """Derive task-specific suitability (अनुकूल / मध्यम / प्रतिकूल) without any percentages."""
    # General Navatara: 1,2,4,6,8,9 favorable; 3,5,7 unfavorable
    base_fav = tara_idx in {1, 2, 4, 6, 8, 9}
    # Nakshatra nature groups (simplified classical Muhurta mapping)
    fixed_naks = {4, 12, 21, 26}       # Rohini, U.Phalguni, U.Ashadha, U.Bhadrapada
    movable_naks = {7, 15, 22, 23, 24} # Punarvasu, Swati, Shravana, Dhanishtha, Shatabhisha
    sharp_naks = {6, 9, 18, 19}        # Ardra, Ashlesha, Jyeshtha, Mula

    def _cat(cond_good: bool, cond_bad: bool) -> str:
        if cond_bad:
            return "प्रतिकूल"
        if cond_good:
            return "अनुकूल"
        return "मध्यम"

    return {
        "business": _cat(base_fav and tara_idx in {2, 4, 6, 8, 9}, tara_idx in {3, 5, 7}),
        "job": _cat(base_fav, tara_idx in {5, 7}),
        "finance": _cat(tara_idx in {2, 4, 6, 9}, tara_idx in {3, 5, 7}),
        "marriage": _cat(base_fav and (nak_idx_27 not in sharp_naks), tara_idx in {3, 5, 7} or (nak_idx_27 in sharp_naks)),
        "love": _cat(tara_idx in {2, 4, 6, 8, 9}, tara_idx in {5, 7}),
        "travel": _cat(base_fav and (nak_idx_27 in movable_naks or tara_idx in {2, 4, 8, 9}), tara_idx in {3, 7}),
        "education": _cat(base_fav and (nak_idx_27 not in sharp_naks), tara_idx in {5, 7}),
        "major_decisions": _cat(tara_idx in {2, 4, 6, 8, 9} and (nak_idx_27 in fixed_naks or base_fav), tara_idx in {1, 3, 5, 7}),
    }


def compute_daily_navatara(
    birth_nak_idx_27: int,
    report_year: int,
    report_month: int,
    tz_name: str,
) -> list[dict[str, Any]]:
    """Compute day-by-day Navatara intervals for the entire month, splitting days on nakshatra change."""
    tz = pytz.timezone(tz_name)
    days_in_month = calendar.monthrange(report_year, report_month)[1]
    daily_rows: list[dict[str, Any]] = []

    def _moon_nak(dt_loc: datetime) -> int:
        jd = datetime_to_jd(dt_loc.astimezone(pytz.UTC))
        res, _ = swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)
        return int(math.floor((res[0] % 360.0) / (360.0 / 27.0))) + 1  # 1..27

    for day in range(1, days_in_month + 1):
        day_start = tz.localize(datetime(report_year, report_month, day, 0, 0, 0))
        day_end = tz.localize(datetime(report_year, report_month, day, 23, 59, 0))

        # Sample every 30 mins to find exact nakshatra transitions within this day
        curr = day_start
        curr_nak = _moon_nak(curr)
        seg_start = curr
        segments: list[tuple[datetime, datetime, int]] = []

        while curr < day_end:
            nxt = min(curr + timedelta(minutes=30), day_end)
            nxt_nak = _moon_nak(nxt)
            if nxt_nak != curr_nak:
                segments.append((seg_start, nxt, curr_nak))
                seg_start = nxt
                curr_nak = nxt_nak
            curr = nxt
        segments.append((seg_start, day_end, curr_nak))

        for s_dt, e_dt, nak_idx in segments:
            dist = ((nak_idx - birth_nak_idx_27) % 27) + 1
            tara_idx = ((dist - 1) % 9) + 1
            tara = NAVA_TARAS[tara_idx - 1]
            general_cat = "अनुकूल" if tara["favorable"] else "प्रतिकूल"
            tasks = _task_suitability(tara_idx, nak_idx)

            daily_rows.append({
                "date": day_start.strftime("%Y-%m-%d"),
                "start_time": s_dt.strftime("%H:%M"),
                "end_time": e_dt.strftime("%H:%M"),
                "nakshatra_hi": NAKSHATRAS_27[nak_idx - 1]["hi"],
                "tara_number": tara_idx,
                "tara_hi": tara["hi"],
                "general_category": general_cat,
                "tasks": tasks,
            })

    return daily_rows
