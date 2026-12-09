"""8 Special Vedic Astrology Modules with exact user-specified formulas."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "deva_keralam_150.json"

with open(DATA_PATH, "r", encoding="utf-8") as f:
    _DEVA_KERALAM_ROWS: list[dict[str, Any]] = json.load(f)

# Build lookup: nature -> {number: row}
_DEVA_LOOKUP: dict[str, dict[int, dict[str, Any]]] = {
    "movable": {row["movable"]: row for row in _DEVA_KERALAM_ROWS},
    "fixed": {row["fixed"]: row for row in _DEVA_KERALAM_ROWS},
    "dual": {row["dual"]: row for row in _DEVA_KERALAM_ROWS},
}

PUSHKARA_BHAGA_DEGREES = {
    1: 21.0, 2: 14.0, 3: 18.0, 4: 8.0,
    5: 19.0, 6: 9.0, 7: 24.0, 8: 11.0,
    9: 23.0, 10: 14.0, 11: 19.0, 12: 9.0,
}

PUSHKARA_NAVAMSHA_MAP = {
    "fire": {7, 9},
    "earth": {3, 5},
    "air": {6, 8},
    "water": {1, 3},
}


def evaluate_special_modules(bodies: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Evaluate all 8 special modules for every planet and Ascendant."""
    results: dict[str, dict[str, Any]] = {}

    for name, body in bodies.items():
        sign_idx = body["sign_index"]
        nature = body["sign_nature"]  # movable, fixed, dual
        element = body["sign_element"]  # fire, earth, air, water
        deg = body["deg_in_sign"]  # 0 <= deg < 30

        # Navamsha number N = FLOOR(deg_in_sign * 60 / 200) + 1
        nav_n = int(math.floor((deg * 60.0) / 200.0)) + 1
        if nav_n > 9:
            nav_n = 9

        # 1. Parashari Vish Navamsha
        parashari_target = {"movable": 9, "fixed": 5, "dual": 3}[nature]
        is_parashari_vish = (nav_n == parashari_target)

        # 2. Sarpa/Bhujanga Vish Navamsha: Aries(1), Taurus(2), Virgo(6), Sagittarius(9) -> 1st (0 <= D < 3°20')
        is_sarpa = (sign_idx in {1, 2, 6, 9}) and (0.0 <= deg < (3.0 + 20.0 / 60.0))

        # 3. Gridhra Vish Navamsha: Gemini(3), Leo(5), Libra(7), Aquarius(11) -> 5th (13°20' <= D < 16°40')
        is_gridhra = (sign_idx in {3, 5, 7, 11}) and ((13.0 + 20.0 / 60.0) <= deg < (16.0 + 40.0 / 60.0))

        # 4. Shukara/Varaha Vish Navamsha: Cancer(4), Scorpio(8), Capricorn(10), Pisces(12) -> 9th (26°40' <= D < 30°00')
        is_shukara = (sign_idx in {4, 8, 10, 12}) and ((26.0 + 40.0 / 60.0) <= deg < 30.0)

        # 5. Deva Keralam Vish Nadi Amsha: N = FLOOR(minutes_in_sign / 12) + 1
        minutes_in_sign = deg * 60.0
        nadi_n = int(math.floor(minutes_in_sign / 12.0)) + 1
        if nadi_n > 150:
            nadi_n = 150
        nadi_row = _DEVA_LOOKUP[nature][nadi_n]
        nadi_name = nadi_row["name"]
        is_special_nadi = nadi_name in {"Kaalakoota", "Vishaakhyaa", "Vishanaashini"}

        # 6. Nishakara Nadi Amsha
        if nature == "movable":
            is_nishakara = (19.6 <= deg < 19.8)  # 19°36' - 19°48'
        elif nature == "fixed":
            is_nishakara = (10.2 <= deg < 10.4)  # 10°12' - 10°24'
        else:
            is_nishakara = (4.6 <= deg < 4.8)    # 4°36' - 4°48'

        # 7. Pushkara Bhaga (Strict single-classification priority)
        pb_deg = PUSHKARA_BHAGA_DEGREES[sign_idx]
        if abs(deg - pb_deg) <= (1.0 / 60.0):  # Exact degree (within 1 arcminute)
            pushkara_bhaga_status = "सटीक पुष्कर बिंदु"
            pushkara_bhaga_test1 = True
            pushkara_bhaga_test2 = False  # Never double-count
        elif (pb_deg - 1.0) <= deg <= pb_deg:
            pushkara_bhaga_status = "एक डिग्री पुष्कर क्षेत्र"
            pushkara_bhaga_test1 = False
            pushkara_bhaga_test2 = True
        else:
            pushkara_bhaga_status = "लागू नहीं"
            pushkara_bhaga_test1 = False
            pushkara_bhaga_test2 = False

        # 8. Pushkara Navamsha
        is_pushkara_nav = nav_n in PUSHKARA_NAVAMSHA_MAP[element]

        results[name] = {
            "name": name,
            "name_hi": body["name_hi"],
            "sign_hi": body["sign_hi"],
            "dms": body["dms"],
            "navamsha_number": nav_n,
            "parashari_vish_navamsha": is_parashari_vish,
            "sarpa_bhujanga_vish_navamsha": is_sarpa,
            "gridhra_vish_navamsha": is_gridhra,
            "shukara_varaha_vish_navamsha": is_shukara,
            "deva_keralam_nadi_amsha": {
                "number": nadi_n,
                "name": nadi_name,
                "is_special_vish": is_special_nadi,
            },
            "nishakara_nadi_amsha": is_nishakara,
            "pushkara_bhaga": {
                "target_degree": pb_deg,
                "status": pushkara_bhaga_status,
                "exact_point": pushkara_bhaga_test1,
                "one_degree_zone": pushkara_bhaga_test2,
            },
            "pushkara_navamsha": is_pushkara_nav,
        }

    return results
