"""Deterministic Panchang (Tithi, Vara, Yoga, Karana) and 12 Life Areas summary."""

from __future__ import annotations

import math
from datetime import datetime
from typing import Any

from .constants import PLANET_NAMES_HI, SIGNS

TITHI_NAMES = [
    "प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी", "पंचमी", "षष्ठी", "सप्तमी", "अष्टमी",
    "नवमी", "दशमी", "एकादशी", "द्वादशी", "त्रयोदशी", "चतुर्दशी", "पूर्णिमा",
    "प्रतिपदा (कृष्ण)", "द्वितीया (कृष्ण)", "तृतीया (कृष्ण)", "चतुर्थी (कृष्ण)", "पंचमी (कृष्ण)",
    "षष्ठी (कृष्ण)", "सप्तमी (कृष्ण)", "अष्टमी (कृष्ण)", "नवमी (कृष्ण)", "दशमी (कृष्ण)",
    "एकादशी (कृष्ण)", "द्वादशी (कृष्ण)", "त्रयोदशी (कृष्ण)", "चतुर्दशी (कृष्ण)", "अमावस्या",
]

VARA_NAMES = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]

YOGA_NAMES = [
    "विष्कम्भ", "प्रीति", "आयुष्मान", "सौभाग्य", "शोभन", "अतिगण्ड", "सुकर्मा", "धृति", "शूल",
    "गण्ड", "वृद्धि", "ध्रुव", "व्याघात", "हर्षण", "वज्र", "सिद्धि", "व्यतीपात", "वरीयान",
    "परिघ", "शिव", "सिद्ध", "साध्य", "शुभ", "शुक्ल", "ब्रह्म", "ऐन्द्र", "वैधृति",
]

KARANA_MOVABLE = ["बव", "बालव", "कौलव", "तैतिल", "गर", "वणिज", "विष्टि (भद्रा)"]


def compute_panchang(sun_lon: float, moon_lon: float, dt_local_iso: str) -> dict[str, str]:
    """Compute Tithi, Vara, Yoga, Karana from sidereal Sun & Moon longitudes."""
    diff = (moon_lon - sun_lon) % 360.0
    tithi_idx = int(math.floor(diff / 12.0)) % 30
    paksha = "शुक्ल पक्ष" if tithi_idx < 15 else "कृष्ण पक्ष"

    yoga_sum = (sun_lon + moon_lon) % 360.0
    yoga_idx = int(math.floor(yoga_sum / (360.0 / 27.0))) % 27

    karana_idx = int(math.floor(diff / 6.0)) % 60
    if karana_idx == 0:
        karana = "किंस्तुघ्न"
    elif karana_idx == 57:
        karana = "शकुनि"
    elif karana_idx == 58:
        karana = "चतुष्पद"
    elif karana_idx == 59:
        karana = "नाग"
    else:
        karana = KARANA_MOVABLE[(karana_idx - 1) % 7]

    dt_obj = datetime.fromisoformat(dt_local_iso)
    vara = VARA_NAMES[dt_obj.weekday()]

    return {
        "tithi": f"{TITHI_NAMES[tithi_idx]} ({paksha})",
        "vara": vara,
        "yoga": YOGA_NAMES[yoga_idx],
        "karana": karana,
    }


def compute_life_areas(
    natal: dict[str, Any],
    dasha: dict[str, Any],
    transits: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build structured AstroSage-style cards for all 12 life areas from real chart data."""
    bodies = natal["bodies"]
    asc_sign = natal["ascendant_sign"]
    active_d = dasha["active_in_month"][0] if dasha["active_in_month"] else None
    dasha_str = (
        f"{active_d['mahadasha_hi']} / {active_d['antardasha_hi']} / {active_d['pratyantardasha_hi']}"
        if active_d else "उपलब्ध नहीं"
    )

    def _house_info(h: int) -> tuple[str, str, list[str]]:
        s_idx = ((asc_sign - 1 + (h - 1)) % 12) + 1
        lord_en = SIGNS[s_idx - 1]["lord"]
        occ = [b["name_hi"] for k, b in bodies.items() if k != "Ascendant" and b["house"] == h]
        return SIGNS[s_idx - 1]["hi"], PLANET_NAMES_HI[lord_en], occ

    areas_spec = [
        (1, "स्वास्थ्य एवं शारीरिक स्थिति", "Health & Vitality", "लग्न, 6ठा, 8वाँ एवं 12वाँ भाव"),
        (4, "मानसिक स्थिति एवं तनाव", "Mind & Emotional Balance", "चंद्रमा एवं चतुर्थ भाव"),
        (10, "करियर एवं नौकरी", "Career & Profession", "दशम भाव, सूर्य एवं शनि"),
        (7, "व्यापार एवं साझेदारी", "Business & Partnerships", "सप्तम, दशम एवं एकादश भाव"),
        (2, "धन एवं आय", "Wealth & Income", "द्वितीय एवं एकादश भाव"),
        (4, "निवेश एवं संपत्ति", "Property & Investments", "चतुर्थ भाव एवं D4"),
        (7, "विवाह एवं दांपत्य", "Marriage & Spouse", "सप्तम भाव, शुक्र एवं D9"),
        (5, "प्रेम एवं संबंध", "Love & Relationships", "पंचम, सप्तम भाव एवं शुक्र"),
        (5, "परिवार एवं संतान", "Family & Children", "द्वितीय, पंचम भाव एवं D7"),
        (5, "शिक्षा एवं प्रतियोगिता", "Education & Exams", "चतुर्थ, पंचम भाव एवं D24"),
        (9, "यात्रा एवं विदेश", "Travel & Foreign", "तृतीय, नवम एवं द्वादश भाव"),
        (9, "प्रतिष्ठा एवं आध्यात्मिकता", "Status & Spirituality", "नवम, दशम, द्वादश भाव एवं D20"),
    ]

    cards = []
    for h_num, title_hi, title_en, focus in areas_spec:
        sign_hi, lord_hi, occ = _house_info(h_num)
        t_in_h = [t["planet_hi"] for t in transits if t["house_from_lagna"] == h_num]
        cards.append({
            "house": h_num,
            "title_hi": title_hi,
            "title_en": title_en,
            "focus": focus,
            "house_sign_hi": sign_hi,
            "house_lord_hi": lord_hi,
            "natal_occupants": occ,
            "monthly_transiting_planets": t_in_h,
            "active_dasha": dasha_str,
        })
    return cards
