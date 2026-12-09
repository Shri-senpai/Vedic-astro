"""Beginner-friendly, live user-number explanation generator for all calculation modules."""

from __future__ import annotations

from typing import Any


def build_explanation_steps(
    meta: dict[str, Any],
    natal: dict[str, Any],
    special_modules: dict[str, Any],
    sanghatika: dict[str, Any],
    dasha: dict[str, Any],
    strength: dict[str, Any],
    marakesha: dict[str, Any],
    daily_navatara: list[dict[str, Any]],
) -> dict[str, Any]:
    """Generate structured bilingual (EN + HI) step-by-step math explanations using the user's real numbers."""
    asc = natal["bodies"]["Ascendant"]
    moon = natal["bodies"]["Moon"]
    ayanamsa = natal["ayanamsa_lahiri"]

    # 1. Sky & Chart Setup
    sky_setup = {
        "title_en": "Sky & Chart Setup (D1, D9, Whole Sign, Lahiri)",
        "title_hi": "आकाश एवं कुंडली निर्माण (D1, D9, Whole Sign, लाहिड़ी अयनांश)",
        "steps": [
            {
                "en": f"Your birth time ({meta['birth_time']}) and place ({meta['birth_place']} → {meta['birth_location']['latitude']}°, {meta['birth_location']['longitude']}°) determine the rising sign (Lagna) on the eastern horizon: {asc['sign_en']} ({asc['dms']}).",
                "hi": f"आपका जन्मसमय ({meta['birth_time']}) और जन्मस्थान ({meta['birth_place']} → {meta['birth_location']['latitude']}°, {meta['birth_location']['longitude']}°) पूर्वी क्षितिज पर उदित लग्न तय करते हैं: {asc['sign_hi']} ({asc['dms']})।",
            },
            {
                "en": f"Lahiri Ayanamsa ({ayanamsa:.4f}°) adjusts for Earth's slow axial wobble (precession) so zodiac signs align with the actual background stars (Nirayana / Sidereal).",
                "hi": f"लाहिड़ी अयनांश ({ayanamsa:.4f}°) पृथ्वी की धुरी के धीमे झुकाव (अयन गति) को समायोजित करता है ताकि राशियाँ वास्तविक नक्षत्रों से मेल खाएँ (निरयन पद्धति)।",
            },
            {
                "en": f"Whole Sign houses: House 1 starts at {asc['sign_en']} (0°–30°), House 2 is the next sign, and so on. For D9 (Navamsha), each 30° sign is sliced into 9 equal parts of 3°20' (200 arcminutes) each; your Lagna ({asc['dms']}) falls in {asc['d9_sign_hi']} Navamsha.",
                "hi": f"Whole Sign भाव: पहला भाव {asc['sign_hi']} (0°–30°) से शुरू होता है, दूसरा भाव अगली राशि है। D9 (नवमांश) के लिए प्रत्येक 30° राशि को 3°20' (200 कला) के 9 बराबर भागों में बाँटा जाता है; आपका लग्न ({asc['dms']}) {asc['d9_sign_hi']} नवमांश में आता है।",
            },
        ],
    }

    # 2. All 8 Special Modules (pick Ascendant + Sun/Moon or first matched planet as live examples)
    sample_planets = [v for k, v in special_modules.items() if k in ("Ascendant", "Sun", "Moon", "Mars", "Jupiter")]
    parashari_examples = []
    sarpa_gridhra_shukara_examples = []
    deva_examples = []
    nishakara_examples = []
    pushkara_bhaga_examples = []
    pushkara_nav_examples = []

    for m in sample_planets:
        b = natal["bodies"][m["name"]]
        deg = b["deg_in_sign"]
        total_min = deg * 60.0
        nav_n = m["navamsha_number"]
        nature = b["sign_nature"]
        target_nav = {"movable": 9, "fixed": 5, "dual": 3}[nature]

        parashari_examples.append({
            "en": f"{m['name']} ({b['sign_en']} {m['dms']}): {deg:.2f}° × 60 = {total_min:.1f}' → FLOOR({total_min:.1f} ÷ 200) + 1 = {nav_n}. Sign is {nature} (target={target_nav}) → {'MATCH' if m['parashari_vish_navamsha'] else 'No match'}.",
            "hi": f"{m['name_hi']} ({m['sign_hi']} {m['dms']}): {deg:.2f}° × 60 = {total_min:.1f}' → FLOOR({total_min:.1f} ÷ 200) + 1 = {nav_n}। राशि {nature} है (लक्ष्य={target_nav}) → {'लागू' if m['parashari_vish_navamsha'] else 'लागू नहीं'}।",
        })

        nadi = m["deva_keralam_nadi_amsha"]
        dir_text_en = "forward 1→150" if nature == "movable" else ("reverse 150→1" if nature == "fixed" else "wrap-around 76→150→1→75")
        dir_text_hi = "सीधा क्रम 1→150" if nature == "movable" else ("उल्टा क्रम 150→1" if nature == "fixed" else "चक्रीय क्रम 76→150→1→75")
        deva_examples.append({
            "en": f"{m['name']}: FLOOR({total_min:.1f}' ÷ 12) + 1 = slice #{nadi['number']} ({dir_text_en}) → {nadi['name']}{' [Special Vish!]' if nadi['is_special_vish'] else ''}.",
            "hi": f"{m['name_hi']}: FLOOR({total_min:.1f}' ÷ 12) + 1 = भाग #{nadi['number']} ({dir_text_hi}) → {nadi['name']}{' [विशेष विष!]' if nadi['is_special_vish'] else ''}।",
        })

        pb = m["pushkara_bhaga"]
        pushkara_bhaga_examples.append({
            "en": f"{m['name']} in {b['sign_en']} ({deg:.2f}°): Auspicious degree = {pb['target_degree']}° (1° zone: {pb['target_degree']-1}°–{pb['target_degree']}°) → {pb['status']}.",
            "hi": f"{m['name_hi']} ({m['sign_hi']} {deg:.2f}°): शुभ अंश = {pb['target_degree']}° (1° क्षेत्र: {pb['target_degree']-1}°–{pb['target_degree']}°) → {pb['status']}।",
        })

        pushkara_nav_examples.append({
            "en": f"{m['name']} ({b['sign_element']} sign, Navamsha #{nav_n}) → {'Pushkara Navamsha' if m['pushkara_navamsha'] else 'Not in Pushkara slot'}.",
            "hi": f"{m['name_hi']} ({b['sign_element']} तत्व, नवमांश #{nav_n}) → {'पुष्कर नवमांश' if m['pushkara_navamsha'] else 'लागू नहीं'}।",
        })

    # Sarpa / Gridhra / Shukara summary
    for m in special_modules.values():
        if m["sarpa_bhujanga_vish_navamsha"] or m["gridhra_vish_navamsha"] or m["shukara_varaha_vish_navamsha"]:
            matched = []
            if m["sarpa_bhujanga_vish_navamsha"]: matched.append("Sarpa (0°00'–3°20')")
            if m["gridhra_vish_navamsha"]: matched.append("Gridhra (13°20'–16°40')")
            if m["shukara_varaha_vish_navamsha"]: matched.append("Shukara (26°40'–30°00')")
            sarpa_gridhra_shukara_examples.append({
                "en": f"{m['name']} ({m['sign_hi']} {m['dms']}) matched: {', '.join(matched)}.",
                "hi": f"{m['name_hi']} ({m['sign_hi']} {m['dms']}) में लागू: {', '.join(matched)}।",
            })
        if m["nishakara_nadi_amsha"]:
            nishakara_examples.append({
                "en": f"{m['name']} ({m['sign_hi']} {m['dms']}) falls in the 12-minute Nishakara window.",
                "hi": f"{m['name_hi']} ({m['sign_hi']} {m['dms']}) 12-कला की निशाकर सीमा में आता है।",
            })

    if not sarpa_gridhra_shukara_examples:
        sarpa_gridhra_shukara_examples.append({
            "en": "None of your planets/Lagna fell inside the Sarpa (0°–3°20'), Gridhra (13°20'–16°40'), or Shukara (26°40'–30°00') sign-degree windows.",
            "hi": "आपका कोई भी ग्रह या लग्न सर्प (0°–3°20'), गृध्र (13°20'–16°40') या शूकर (26°40'–30°00') की निर्धारित राशि-अंश सीमा में नहीं आया।",
        })
    if not nishakara_examples:
        nishakara_examples.append({
            "en": "No planet/Lagna fell in the 12-minute Nishakara Nadi Amsha window (Movable 19°36'–19°48', Fixed 10°12'–10°24', Dual 4°36'–4°48').",
            "hi": "कोई भी ग्रह/लग्न 12-कला की निशाकर नाडियांश सीमा (चर 19°36'–19°48', स्थिर 10°12'–10°24', द्विस्वभाव 4°36'–4°48') में नहीं आया।",
        })

    special_modules_exp = {
        "title_en": "8 Special Modules — Live Step-by-Step Math",
        "title_hi": "अष्ट विशेष गणना मॉड्यूल — लाइव चरणबद्ध गणित",
        "groups": [
            {"name_en": "1. Parashari Vish Navamsha", "name_hi": "1. पाराशरी विष नवमांश", "steps": parashari_examples},
            {"name_en": "2–4. Sarpa, Gridhra & Shukara Vish Navamsha", "name_hi": "2–4. सर्प, गृध्र एवं शूकर विष नवमांश", "steps": sarpa_gridhra_shukara_examples},
            {"name_en": "5. Deva Keralam Vish Nadi Amsha (150 slices)", "name_hi": "5. देव केरलम विष नाडियांश (150 भाग)", "steps": deva_examples},
            {"name_en": "6. Nishakara Nadi Amsha (12' window)", "name_hi": "6. निशाकर नाडियांश (12' सीमा)", "steps": nishakara_examples},
            {"name_en": "7. Pushkara Bhaga (Single-Classification Priority)", "name_hi": "7. पुष्कर भाग (एकल वर्गीकरण प्राथमिकता)", "steps": pushkara_bhaga_examples},
            {"name_en": "8. Pushkara Navamsha (Elemental Slots)", "name_hi": "8. पुष्कर नवमांश (तत्व आधारित)", "steps": pushkara_nav_examples},
        ],
    }

    # 3. Sanghatika Nakshatra
    m27 = sanghatika["method_27"]
    m28 = sanghatika["method_28"]
    sanghatika_exp = {
        "title_en": "Sanghatika Nakshatra (27 vs. 28 Star Wheel)",
        "title_hi": "संघातिक नक्षत्र (27 बनाम 28 नक्षत्र चक्र)",
        "steps": [
            {
                "en": f"27-Star Cycle (no Abhijit): Counting your birth star {m27['birth_nakshatra']['en']} (#{m27['birth_nakshatra']['index']}) as #1, the 16th star is {m27['sanghatika_16th']['en']} (#{m27['sanghatika_16th']['index']}).",
                "hi": f"27 नक्षत्र चक्र (अभिजित रहित): आपके जन्म नक्षत्र {m27['birth_nakshatra']['hi']} (#{m27['birth_nakshatra']['index']}) को 1 मानकर गिनने पर 16वाँ नक्षत्र {m27['sanghatika_16th']['hi']} (#{m27['sanghatika_16th']['index']}) आता है।",
            },
            {
                "en": f"28-Star Cycle (with Abhijit at 276°40'–280°53'20\"): Counting {m28['birth_nakshatra']['en']} (#{m28['birth_nakshatra']['index']}) as #1, the 16th star is {m28['sanghatika_16th']['en']} (#{m28['sanghatika_16th']['index']}).",
                "hi": f"28 नक्षत्र चक्र (अभिजित सहित): {m28['birth_nakshatra']['hi']} (#{m28['birth_nakshatra']['index']}) को 1 मानकर गिनने पर 16वाँ नक्षत्र {m28['sanghatika_16th']['hi']} (#{m28['sanghatika_16th']['index']}) आता है।",
            },
        ],
    }

    # 4. Vimshottari Dasha
    active_d = dasha["active_in_month"][0] if dasha["active_in_month"] else None
    dasha_exp = {
        "title_en": "Vimshottari Dasha Calculation",
        "title_hi": "विम्शोत्तरी दशा गणना",
        "steps": [
            {
                "en": f"Your Moon ({moon['dms']} in {moon['sign_en']}) is in {moon['nakshatra']['en']} (lord: {moon['nakshatra']['lord']}). The remaining fraction of this star at birth sets the starting Mahadasha balance.",
                "hi": f"आपका चंद्रमा ({moon['sign_hi']} {moon['dms']}) {moon['nakshatra']['hi']} नक्षत्र (स्वामी: {dasha['birth_dasha_lord']}) में है। जन्म के समय इस नक्षत्र का शेष अंश प्रारंभिक महादशा अवधि तय करता है।",
            },
            {
                "en": (
                    f"Active in {meta['report_month']}/{meta['report_year']}: {active_d['mahadasha']} → {active_d['antardasha']} → {active_d['pratyantardasha']} ({active_d['start_local']} to {active_d['end_local']})."
                    if active_d else "No active period found."
                ),
                "hi": (
                    f"{meta['report_month']}/{meta['report_year']} में सक्रिय दशा: {active_d['mahadasha_hi']} → {active_d['antardasha_hi']} → {active_d['pratyantardasha_hi']} ({active_d['start_local']} से {active_d['end_local']})।"
                    if active_d else "कोई सक्रिय दशा नहीं मिली।"
                ),
            },
        ],
    }

    # 5. Shadbala, Bhavabala & Dual Marakesha
    strong_marakas = [x["planet_hi"] for x in marakesha["user_special_method"] if x["is_strong_marakesha"]]
    strength_maraka_exp = {
        "title_en": "Shadbala, Bhavabala & Dual Marakesha",
        "title_hi": "षड्बल, भावबल एवं द्वि-पद्धति मारकेश",
        "steps": [
            {
                "en": "Shadbala measures 6 strength factors (Positional, Directional, Time, Motional, Natural, Aspectual). Computable components are summed honestly; unavailable micro-components are flagged rather than guessed.",
                "hi": "षड्बल 6 शक्ति घटकों (स्थान, दिग्, काल, चेष्टा, नैसर्गिक, दृष्टि) को मापता है। उपलब्ध घटकों का ही योग दिया गया है और अनुपलब्ध घटकों को स्पष्ट रूप से चिह्नित किया गया है।",
            },
            {
                "en": f"User's Custom Marakesha Method counts ownership of houses {{2, 3, 6, 7, 8, 11, 12}} (2x ownership = Strong Marakesha: {', '.join(strong_marakas) if strong_marakas else 'None'}). Classical Parashari Method separately checks 2nd & 7th house lords ({', '.join(marakesha['parashari_method']['primary_parashari_marakas'])}).",
                "hi": f"उपयोगकर्ता की विशेष मारकेश पद्धति भाव {{2, 3, 6, 7, 8, 11, 12}} के स्वामित्व की गिनती करती है (2 बार स्वामित्व = प्रबल मारकेश: {', '.join(strong_marakas) if strong_marakas else 'कोई नहीं'})। पाराशरी पद्धति अलग से द्वितीय एवं सप्तम भाव के स्वामियों ({', '.join(marakesha['parashari_method']['primary_parashari_marakas'])}) का विश्लेषण करती है।",
            },
        ],
    }

    # 6. Monthly Transits & Daily Navatara
    sample_nav = daily_navatara[0] if daily_navatara else None
    navatara_exp = {
        "title_en": "Monthly Transits & Daily Navatara",
        "title_hi": "मासिक ग्रह गोचर एवं दैनिक नवतारा",
        "steps": [
            {
                "en": (
                    f"Each day's Moon Nakshatra is counted from your birth star ({moon['nakshatra']['en']}) modulo 9 to get the Tara (1–9). For example, on {sample_nav['date']} ({sample_nav['start_time']}–{sample_nav['end_time']}), Moon is in {sample_nav['nakshatra_hi']} → Tara #{sample_nav['tara_number']} ({sample_nav['tara_hi']}) → {sample_nav['general_category']}."
                    if sample_nav else "Daily Navatara computed for the month."
                ),
                "hi": (
                    f"प्रत्येक दिन के चंद्र नक्षत्र की गिनती आपके जन्म नक्षत्र ({moon['nakshatra']['hi']}) से करके 9 से भाग देने पर तारा (1–9) प्राप्त होता है। उदाहरण: {sample_nav['date']} ({sample_nav['start_time']}–{sample_nav['end_time']}) को चंद्रमा {sample_nav['nakshatra_hi']} में है → तारा #{sample_nav['tara_number']} ({sample_nav['tara_hi']}) → {sample_nav['general_category']}।"
                    if sample_nav else "पूरे महीने का दैनिक नवतारा तैयार है।"
                ),
            },
            {
                "en": "Days where the Moon changes Nakshatra mid-day are split into separate time blocks. Only 3 clear categories (अनुकूल / मध्यम / प्रतिकूल) are used—never fake percentage scores.",
                "hi": "जिन दिनों चंद्रमा दिन के बीच में नक्षत्र बदलता है, उन्हें अलग-अलग समयखंडों में बाँटा गया है। केवल तीन स्पष्ट वर्ग (अनुकूल / मध्यम / प्रतिकूल) उपयोग किए गए हैं—कोई काल्पनिक प्रतिशत नहीं।",
            },
        ],
    }

    return {
        "sky_setup": sky_setup,
        "special_modules": special_modules_exp,
        "sanghatika": sanghatika_exp,
        "dasha": dasha_exp,
        "strength_maraka": strength_maraka_exp,
        "navatara": navatara_exp,
    }
