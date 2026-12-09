"""Unit tests for deterministic Vedic Astrology engine."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.dasha_strength import compute_marakesha
from engine.sanghatika import compute_sanghatika
from engine.special_modules import evaluate_special_modules
from engine.transits_navatara import compute_daily_navatara


def test_deva_keralam_and_pushkara_single_classification():
    # Aries (movable, fire): 21°00' -> Pushkara Bhaga exact point (must NOT be in 1° zone)
    # Taurus (fixed, earth): 14°00' -> Pushkara Bhaga exact point
    # Aries 0°45' -> N = floor(45/12)+1 = 4 -> Kaalakoota (special)
    bodies = {
        "Ascendant": {
            "name": "Ascendant", "name_hi": "लग्न",
            "sign_index": 1, "sign_hi": "मेष", "sign_nature": "movable", "sign_element": "fire",
            "deg_in_sign": 21.0, "dms": "21°00'00\"", "house": 1,
        },
        "Sun": {
            "name": "Sun", "name_hi": "सूर्य",
            "sign_index": 1, "sign_hi": "मेष", "sign_nature": "movable", "sign_element": "fire",
            "deg_in_sign": 0.75, "dms": "00°45'00\"", "house": 1,
        },
        "Moon": {
            "name": "Moon", "name_hi": "चंद्र",
            "sign_index": 2, "sign_hi": "वृषभ", "sign_nature": "fixed", "sign_element": "earth",
            "deg_in_sign": 18.3, "dms": "18°18'00\"", "house": 2,
        },
    }
    res = evaluate_special_modules(bodies)

    # Pushkara Bhaga strict single-classification priority
    pb_asc = res["Ascendant"]["pushkara_bhaga"]
    assert pb_asc["exact_point"] is True
    assert pb_asc["one_degree_zone"] is False
    assert pb_asc["status"] == "सटीक पुष्कर बिंदु"

    # Sun at Aries 0°45' -> Sarpa Vish Navamsha + Kaalakoota (4)
    assert res["Sun"]["sarpa_bhujanga_vish_navamsha"] is True
    assert res["Sun"]["deva_keralam_nadi_amsha"]["name"] == "Kaalakoota"
    assert res["Sun"]["deva_keralam_nadi_amsha"]["is_special_vish"] is True

    # Moon at Taurus 18°18' -> Fixed rashi, N = floor(1098/12)+1 = 92 -> Fixed 92 is Preetaa;
    # Let's also check Mangalaa Fixed=59 -> N=59 in fixed rashi
    bodies["Mars"] = {
        "name": "Mars", "name_hi": "मंगल",
        "sign_index": 2, "sign_hi": "वृषभ", "sign_nature": "fixed", "sign_element": "earth",
        "deg_in_sign": 11.7, "dms": "11°42'00\"", "house": 2,  # 702' -> floor(702/12)+1 = 59
    }
    res2 = evaluate_special_modules(bodies)
    assert res2["Mars"]["deva_keralam_nadi_amsha"]["name"] == "Mangalaa"


def test_sanghatika_separation():
    res = compute_sanghatika(moon_lon=0.0, report_year=2026, report_month=12, tz_name="Asia/Kolkata")
    assert res["method_27"]["includes_abhijit"] is False
    assert res["method_28"]["includes_abhijit"] is True
    assert res["method_27"]["sanghatika_16th"]["en"] == "Vishakha"
    assert res["method_28"]["sanghatika_16th"]["en"] == "Vishakha"


def test_daily_navatara_no_percentages():
    rows = compute_daily_navatara(birth_nak_idx_27=1, report_year=2026, report_month=12, tz_name="Asia/Kolkata")
    assert len(rows) >= 31
    allowed = {"अनुकूल", "मध्यम", "प्रतिकूल"}
    for r in rows:
        assert r["general_category"] in allowed
        for v in r["tasks"].values():
            assert v in allowed


def test_marakesha_dual_methods():
    bodies = {
        "Ascendant": {"sign_index": 1, "house": 1, "name_hi": "लग्न"},
        "Sun": {"sign_index": 1, "house": 1, "name_hi": "सूर्य"},
        "Moon": {"sign_index": 4, "house": 4, "name_hi": "चंद्र"},
        "Mars": {"sign_index": 1, "house": 1, "name_hi": "मंगल"},
        "Mercury": {"sign_index": 3, "house": 3, "name_hi": "बुध"},
        "Jupiter": {"sign_index": 9, "house": 9, "name_hi": "गुरु"},
        "Venus": {"sign_index": 2, "house": 2, "name_hi": "शुक्र"},
        "Saturn": {"sign_index": 10, "house": 10, "name_hi": "शनि"},
    }
    res = compute_marakesha(bodies)
    # For Aries Ascendant: Venus owns 2 (Taurus) and 7 (Libra) -> count 2 -> strong Marakesha
    venus = next(x for x in res["user_special_method"] if x["planet"] == "Venus")
    assert venus["ownership_count"] == 2
    assert venus["is_strong_marakesha"] is True
    assert "शुक्र" in res["parashari_method"]["primary_parashari_marakas"]
