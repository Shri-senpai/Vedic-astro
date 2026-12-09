"""Vimshottari Dasha, Shadbala/Bhavabala, and Dual Marakesha calculations."""

from __future__ import annotations

import calendar
import math
from datetime import datetime, timedelta
from typing import Any

import pytz

from .constants import (
    EXALTATION_SIGNS,
    DEBILITATION_SIGNS,
    NAKSHATRAS_27,
    PLANET_LORDSHIPS,
    PLANET_NAMES_HI,
    SIGNS,
    VIMSHOTTARI_ORDER,
)

DAYS_PER_YEAR = 365.2425

NAISARGIKA_BALA = {
    "Sun": 60.0,
    "Moon": 51.43,
    "Venus": 42.86,
    "Jupiter": 34.29,
    "Mercury": 25.71,
    "Mars": 17.14,
    "Saturn": 8.57,
}

REQUIRED_SHADBALA = {
    "Sun": 390.0,
    "Moon": 360.0,
    "Mars": 300.0,
    "Mercury": 420.0,
    "Jupiter": 390.0,
    "Venus": 330.0,
    "Saturn": 300.0,
}


def compute_vimshottari_dasha(
    moon_lon: float,
    birth_dt_utc: datetime,
    report_year: int,
    report_month: int,
    tz_name: str,
) -> dict[str, Any]:
    """Compute Vimshottari Mahadasha, Antardasha, and Pratyantardasha active in the report month."""
    nak_span = 360.0 / 27.0
    nak_idx = int(math.floor((moon_lon % 360.0) / nak_span))
    deg_in_nak = (moon_lon % 360.0) - nak_idx * nak_span
    frac_remaining = 1.0 - (deg_in_nak / nak_span)

    birth_lord = NAKSHATRAS_27[nak_idx]["lord"]
    start_order_idx = next(i for i, (lord, _) in enumerate(VIMSHOTTARI_ORDER) if lord == birth_lord)

    tz = pytz.timezone(tz_name)
    days_in_month = calendar.monthrange(report_year, report_month)[1]
    month_start_utc = tz.localize(datetime(report_year, report_month, 1, 0, 0, 0)).astimezone(pytz.UTC)
    month_end_utc = tz.localize(datetime(report_year, report_month, days_in_month, 23, 59, 59)).astimezone(pytz.UTC)

    # Build Mahadashas for 120 years
    md_list = []
    curr_dt = birth_dt_utc
    for offset in range(9):
        lord, years = VIMSHOTTARI_ORDER[(start_order_idx + offset) % 9]
        dur_days = years * DAYS_PER_YEAR * (frac_remaining if offset == 0 else 1.0)
        end_dt = curr_dt + timedelta(days=dur_days)
        md_list.append((lord, years, curr_dt, end_dt))
        curr_dt = end_dt

    active_periods: list[dict[str, Any]] = []
    for md_lord, md_years, md_start, md_end in md_list:
        if md_end < month_start_utc or md_start > month_end_utc:
            continue
        # Antardasha inside this Mahadasha
        md_idx = next(i for i, (l, _) in enumerate(VIMSHOTTARI_ORDER) if l == md_lord)
        ad_curr = md_start
        full_md_days = md_years * DAYS_PER_YEAR
        for ad_off in range(9):
            ad_lord, ad_years = VIMSHOTTARI_ORDER[(md_idx + ad_off) % 9]
            ad_days = full_md_days * (ad_years / 120.0)
            # If first MD was truncated, scale ADs from the true MD start if needed;
            # standard Vimshottari: ADs run from full MD start, we clip to birth_dt_utc
            ad_end = ad_curr + timedelta(days=ad_days)
            if ad_end < month_start_utc or ad_curr > month_end_utc:
                ad_curr = ad_end
                continue

            # Pratyantardasha inside this Antardasha
            ad_idx = next(i for i, (l, _) in enumerate(VIMSHOTTARI_ORDER) if l == ad_lord)
            pd_curr = ad_curr
            for pd_off in range(9):
                pd_lord, pd_years = VIMSHOTTARI_ORDER[(ad_idx + pd_off) % 9]
                pd_days = ad_days * (pd_years / 120.0)
                pd_end = pd_curr + timedelta(days=pd_days)
                if not (pd_end < month_start_utc or pd_curr > month_end_utc):
                    active_periods.append({
                        "mahadasha": md_lord,
                        "mahadasha_hi": PLANET_NAMES_HI[md_lord],
                        "antardasha": ad_lord,
                        "antardasha_hi": PLANET_NAMES_HI[ad_lord],
                        "pratyantardasha": pd_lord,
                        "pratyantardasha_hi": PLANET_NAMES_HI[pd_lord],
                        "start_local": pd_curr.astimezone(tz).strftime("%Y-%m-%d %H:%M %Z"),
                        "end_local": pd_end.astimezone(tz).strftime("%Y-%m-%d %H:%M %Z"),
                    })
                pd_curr = pd_end
            ad_curr = ad_end

    return {
        "birth_nakshatra": NAKSHATRAS_27[nak_idx]["hi"],
        "birth_dasha_lord": PLANET_NAMES_HI[birth_lord],
        "active_in_month": active_periods,
        "dasha_change_in_month": len(active_periods) > 1,
    }


def compute_shadbala_bhavabala(bodies: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Compute computable Shadbala components & Bhavabala; flag unavailable sub-components honestly."""
    shadbala_list = []
    for pname in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
        b = bodies[pname]
        house = b["house"]
        sign_idx = b["sign_index"]

        # 1. Sthana Bala (simplified Uchcha + Swakshetra)
        if EXALTATION_SIGNS.get(pname) == sign_idx:
            sthana = 60.0
        elif DEBILITATION_SIGNS.get(pname) == sign_idx:
            sthana = 5.0
        elif sign_idx in PLANET_LORDSHIPS.get(pname, []):
            sthana = 45.0
        else:
            sthana = 22.5

        # 2. Dig Bala (Directional strength: Sun/Mars=10th, Moon/Venus=4th, Mer/Jup=1st, Sat=7th)
        dig_house = {
            "Sun": 10, "Mars": 10,
            "Moon": 4, "Venus": 4,
            "Mercury": 1, "Jupiter": 1,
            "Saturn": 7,
        }[pname]
        dist = abs(house - dig_house)
        if dist > 6:
            dist = 12 - dist
        dig = round(60.0 * (1.0 - dist / 6.0), 2)

        # 3. Naisargika Bala (exact)
        naisargika = NAISARGIKA_BALA[pname]

        # 4. Cheshta Bala (retrograde planets get high motional strength)
        cheshta = 45.0 if b["retrograde"] else 20.0

        # 5. Kala & Drik Bala: flagged as approximate/partial without full epochal hora/aspectual tables
        kala = None
        drik = None

        partial_total = round(sthana + dig + naisargika + cheshta, 2)
        req = REQUIRED_SHADBALA[pname]
        shadbala_list.append({
            "planet": pname,
            "planet_hi": b["name_hi"],
            "sthana_bala": sthana,
            "dig_bala": dig,
            "kala_bala": kala,
            "cheshta_bala": cheshta,
            "naisargika_bala": naisargika,
            "drik_bala": drik,
            "computable_total_virupas": partial_total,
            "required_virupas": req,
            "note": "कालबल एवं दृष्टिबल का सूक्ष्म खगोलीय डेटा आंशिक होने से केवल उपलब्ध घटकों का योग दिया गया है।",
        })

    # Bhavabala for 12 houses
    asc_sign = bodies["Ascendant"]["sign_index"]
    bhavabala_list = []
    for h in range(1, 13):
        h_sign = ((asc_sign - 1 + (h - 1)) % 12) + 1
        h_lord = SIGNS[h_sign - 1]["lord"]
        occupants = [b["name_hi"] for k, b in bodies.items() if k != "Ascendant" and b["house"] == h]
        lord_house = bodies[h_lord]["house"]
        # Simple structural strength indicator
        score = 50.0 + (15.0 if lord_house in {1, 4, 5, 7, 9, 10, 11} else -10.0) + len(occupants) * 5.0
        bhavabala_list.append({
            "house": h,
            "sign_hi": SIGNS[h_sign - 1]["hi"],
            "lord": h_lord,
            "lord_hi": PLANET_NAMES_HI[h_lord],
            "lord_house": lord_house,
            "occupants": occupants,
            "relative_strength": round(score, 1),
        })

    return {
        "shadbala": shadbala_list,
        "bhavabala": bhavabala_list,
    }


def compute_marakesha(bodies: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Compute User's Special Marakesha Method ({2,3,6,7,8,11,12}) and Parashari Maraka strictly separately."""
    asc_sign = bodies["Ascendant"]["sign_index"]
    target_houses = {2, 3, 6, 7, 8, 11, 12}

    # Map each house 1..12 to its sign & lord
    house_lords = {}
    for h in range(1, 13):
        s_idx = ((asc_sign - 1 + (h - 1)) % 12) + 1
        house_lords[h] = SIGNS[s_idx - 1]["lord"]

    # 1. User's Special Marakesha Method
    user_method = []
    for pname in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
        owned_houses = [h for h, lord in house_lords.items() if lord == pname]
        maraka_owned = [h for h in owned_houses if h in target_houses]
        count = len(maraka_owned)
        user_method.append({
            "planet": pname,
            "planet_hi": PLANET_NAMES_HI[pname],
            "all_owned_houses": owned_houses,
            "target_houses_owned": maraka_owned,
            "ownership_count": count,
            "is_strong_marakesha": count >= 2,
            "natal_house": bodies[pname]["house"],
        })

    # 2. Classical Parashari Maraka Method (2nd and 7th houses)
    lord_2 = house_lords[2]
    lord_7 = house_lords[7]
    occ_2 = [b["name_hi"] for k, b in bodies.items() if k != "Ascendant" and b["house"] == 2]
    occ_7 = [b["name_hi"] for k, b in bodies.items() if k != "Ascendant" and b["house"] == 7]

    parashari_method = {
        "second_house_lord": PLANET_NAMES_HI[lord_2],
        "seventh_house_lord": PLANET_NAMES_HI[lord_7],
        "second_house_occupants": occ_2,
        "seventh_house_occupants": occ_7,
        "primary_parashari_marakas": list({PLANET_NAMES_HI[lord_2], PLANET_NAMES_HI[lord_7]}),
    }

    return {
        "user_special_method": user_method,
        "parashari_method": parashari_method,
    }
