"""AI Report Synthesizer using OpenRouter (with deterministic Hindi fallback)."""

from __future__ import annotations

import json
import os
from typing import Any

import httpx

from .drive_sync import get_cached_rulebook


def _build_system_prompt(rulebook: dict[str, Any]) -> str:
    return (
        "आप एक वरिष्ठ वैदिक ज्योतिषाचार्य, पाराशरी, केरल एवं नाड़ी ज्योतिष विशेषज्ञ हैं।\n"
        "आपको दिए गए सत्यापित खगोलीय एवं गणनात्मक JSON डेटा के आधार पर संपूर्ण मासिक वैदिक ज्योतिषीय रिपोर्ट "
        "शुद्ध, औपचारिक एवं स्पष्ट हिंदी में लिखनी है।\n"
        "अनिवार्य नियम:\n"
        "1. किसी भी संख्या, अंश, तिथि या समय का अनुमान न लगाएँ—केवल दिए गए JSON डेटा का उपयोग करें।\n"
        "2. भाग 16 के ठीक 26-चरणीय क्रम में रिपोर्ट प्रस्तुत करें।\n"
        "3. दैनिक नवतारा में केवल 'अनुकूल', 'मध्यम', 'प्रतिकूल' का उपयोग करें; प्रतिशत (%) बिल्कुल न लिखें।\n"
        "4. कोई पूजा, मंत्र, जाप, दान, रत्न या अनुष्ठान निर्धारित न करें; केवल कमजोर/संतुलन योग्य ग्रहों की पहचान करें।\n"
        "5. AI, ChatGPT या किसी वेबसाइट लिंक का उल्लेख न करें।\n"
        f"6. रिपोर्ट के अंत में यह अनिवार्य वाक्य अवश्य जोड़ें:\n{rulebook['mandatory_disclaimer']}"
    )


def _deterministic_fallback_report(calc: dict[str, Any], rulebook: dict[str, Any]) -> str:
    """Generate a structured Hindi report directly from verified JSON when OPENROUTER_API_KEY is unset."""
    meta = calc["meta"]
    natal = calc["natal"]
    asc = natal["bodies"]["Ascendant"]
    moon = natal["bodies"]["Moon"]
    sangh = calc["sanghatika"]
    dasha = calc["dasha"]

    lines = [
        f"# संपूर्ण एकीकृत वैदिक ज्योतिषीय मासिक रिपोर्ट — {meta['report_month']}/{meta['report_year']}",
        "",
        "## 1. जातक का नाम एवं जन्म विवरण",
        f"- **जातक का नाम:** {meta['full_name']}",
        f"- **जन्मतिथि एवं समय:** {meta['birth_date']} {meta['birth_time']} ({meta['time_reliability']})",
        f"- **जन्मस्थान:** {meta['birth_place']} (अक्षांश: {meta['birth_location']['latitude']}, देशांतर: {meta['birth_location']['longitude']}, समय क्षेत्र: {meta['birth_location']['timezone']})",
    ]
    if meta["time_reliability"] != "Exact":
        lines.append("- **विश्वसनीयता टिप्पणी:** जन्मसमय की विश्वसनीयता पूर्णतः सटीक न होने के कारण लग्न, भाव एवं वर्ग कुंडलियों के सूक्ष्म फलादेश में सावधानी अपेक्षित है।")

    lines.extend([
        "",
        "## 2. गणना के मानक",
        "- **राशि गणना:** निरयन (Sidereal) | **अयनांश:** लाहिड़ी | **दशा:** विम्शोत्तरी | **राहु-केतु:** Mean Node | **भाव प्रणाली:** Whole Sign",
        "",
        "## 3. D1 जन्मकुंडली एवं मूल ग्रह स्थिति",
        f"- **लग्न:** {asc['sign_hi']} ({asc['dms']}), नक्षत्र: {asc['nakshatra']['hi']} (चरण {asc['nakshatra']['pada']})",
        f"- **चंद्र राशि:** {moon['sign_hi']} ({moon['dms']}), जन्म नक्षत्र: {moon['nakshatra']['hi']} (चरण {moon['nakshatra']['pada']})",
        "",
        "## 4. संघातिक एवं 16वाँ संघातिक नक्षत्र (पृथक गणना)",
        f"- **27 नक्षत्र पद्धति (अभिजित रहित):** जन्म नक्षत्र {sangh['method_27']['birth_nakshatra']['hi']} → 16वाँ संघातिक नक्षत्र: **{sangh['method_27']['sanghatika_16th']['hi']}**",
        f"- **28 नक्षत्र पद्धति (अभिजित सहित):** जन्म नक्षत्र {sangh['method_28']['birth_nakshatra']['hi']} → 16वाँ संघातिक नक्षत्र: **{sangh['method_28']['sanghatika_16th']['hi']}**",
        "",
        "## 5. विम्शोत्तरी दशा (रिपोर्ट माह में सक्रिय)",
    ])
    for d in dasha["active_in_month"][:5]:
        lines.append(f"- {d['mahadasha_hi']} / {d['antardasha_hi']} / {d['pratyantardasha_hi']}: {d['start_local']} से {d['end_local']}")

    lines.extend([
        "",
        "## 6. ग्रहों की शुभता, कमजोरी एवं अनिवार्य परामर्श",
        "ऊपर प्रस्तुत आठ विशेष मॉड्यूल, षड्बल, भावबल, मारकेश एवं गोचर के आधार पर कमजोर अथवा संतुलन की आवश्यकता वाले ग्रहों का विवरण तालिकाओं में दर्शाया गया है।",
        "",
        f"> **अनिवार्य परामर्श:** {rulebook['mandatory_disclaimer']}",
    ])
    return "\n".join(lines)


async def synthesize_hindi_report(calc_data: dict[str, Any]) -> dict[str, Any]:
    """Call OpenRouter LLM to synthesize the 26-part Hindi report, or use deterministic fallback."""
    rulebook = get_cached_rulebook()
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-pro-preview-03-25").strip()
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").strip()

    if not api_key:
        return {
            "mode": "deterministic_fallback",
            "report_markdown": _deterministic_fallback_report(calc_data, rulebook),
        }

    system_prompt = _build_system_prompt(rulebook)
    user_prompt = (
        "नीचे जातक का सत्यापित खगोलीय एवं ज्योतिषीय गणना JSON दिया गया है। "
        "भाग 16 के सभी 26 चरणों के क्रम में संपूर्ण मासिक रिपोर्ट हिंदी में तैयार करें:\n\n"
        + json.dumps(calc_data, ensure_ascii=False)
    )

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.3,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return {"mode": "openrouter_llm", "model": model, "report_markdown": content}
    except Exception as exc:
        return {
            "mode": "deterministic_fallback_on_error",
            "error": str(exc),
            "report_markdown": _deterministic_fallback_report(calc_data, rulebook),
        }
