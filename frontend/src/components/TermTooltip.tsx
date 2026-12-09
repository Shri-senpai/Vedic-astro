"use client";

import React, { useState } from "react";

const TERM_DEFINITIONS: Record<string, { en: string; hi: string }> = {
  "अयनांश": {
    en: "Ayanamsa: The angular correction (~24° in Lahiri) for Earth's slow wobble so zodiac signs match real background stars.",
    hi: "अयनांश: पृथ्वी की धुरी के धीमे झुकाव का कोणीय समायोजन (लाहिड़ी ~24°), जिससे राशियाँ वास्तविक नक्षत्रों से मेल खाती हैं।",
  },
  "नवमांश": {
    en: "Navamsha (D9): Divides each 30° sign into 9 equal slices of 3°20' to reveal deeper planetary strength.",
    hi: "नवमांश (D9): प्रत्येक 30° राशि को 3°20' के 9 बराबर भागों में बाँटकर ग्रह की सूक्ष्म शक्ति देखने की पद्धति।",
  },
  "नाडियांश": {
    en: "Nadi Amsha: Divides each 30° sign into 150 tiny 12-arcminute slices for ultra-fine Nadi analysis.",
    hi: "नाडियांश: प्रत्येक 30° राशि को 12-कला (0°12') के 150 सूक्ष्म भागों में बाँटने की नाड़ी पद्धति।",
  },
  "पुष्कर भाग": {
    en: "Pushkara Bhaga: A specific auspicious degree in each sign that nourishes and strengthens planets placed there.",
    hi: "पुष्कर भाग: प्रत्येक राशि का एक विशेष शुभ अंश, जहाँ स्थित ग्रह को पोषण और शुभता मिलती है।",
  },
  "संघातिक": {
    en: "Sanghatika Nakshatra: The 16th star counted from your birth star, watched closely during monthly Moon transits.",
    hi: "संघातिक नक्षत्र: जन्म नक्षत्र से 16वाँ नक्षत्र, जिस पर मासिक चंद्र गोचर के समय विशेष ध्यान दिया जाता है।",
  },
  "नवतारा": {
    en: "Navatara: A 9-star cycle counted from your birth Nakshatra to classify each day as favorable, moderate, or unfavorable.",
    hi: "नवतारा: जन्म नक्षत्र से 9 तारों का चक्र, जिससे प्रत्येक दिन की अनुकूलता (अनुकूल/मध्यम/प्रतिकूल) देखी जाती है।",
  },
  "मारकेश": {
    en: "Marakesha: Planets ruling sensitive house combinations (2nd/7th in Parashari, or {2,3,6,7,8,11,12} in the custom count).",
    hi: "मारकेश: संवेदनशील भावों (पाराशरी में 2/7, या विशेष गिनती में {2,3,6,7,8,11,12}) के स्वामी ग्रह।",
  },
};

export default function TermTooltip({
  term,
  lang,
}: {
  term: keyof typeof TERM_DEFINITIONS | string;
  lang: "en" | "hi";
}) {
  const [show, setShow] = useState(false);
  const def = TERM_DEFINITIONS[term];
  if (!def) return <span>{term}</span>;

  return (
    <span className="relative inline-block">
      <button
        type="button"
        onClick={() => setShow(!show)}
        onMouseEnter={() => setShow(true)}
        onMouseLeave={() => setShow(false)}
        className="underline decoration-dotted decoration-slate-500 underline-offset-2 font-medium text-slate-900 cursor-help"
      >
        {term}
      </button>
      {show && (
        <span className="absolute z-20 left-0 top-full mt-1 w-64 p-2 bg-slate-900 text-white text-[11px] leading-snug rounded shadow-lg">
          {lang === "hi" ? def.hi : def.en}
        </span>
      )}
    </span>
  );
}
