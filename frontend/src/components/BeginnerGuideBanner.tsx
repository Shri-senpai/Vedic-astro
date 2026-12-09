"use client";

import React, { useState } from "react";
import { Info, ChevronDown, ChevronUp } from "lucide-react";

export default function BeginnerGuideBanner({ lang }: { lang: "en" | "hi" }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-white border border-slate-200 rounded-lg p-3.5 no-print">
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between text-left"
      >
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
          <Info className="w-4 h-4 text-slate-600" />
          <span>
            {lang === "hi"
              ? "शुरुआती मार्गदर्शिका: यह वेबसाइट कैसे काम करती है?"
              : "Beginner Guide: How This Site Works"}
          </span>
        </div>
        {expanded ? <ChevronUp className="w-4 h-4 text-slate-500" /> : <ChevronDown className="w-4 h-4 text-slate-500" />}
      </button>

      {expanded && (
        <div className="mt-3 pt-3 border-t border-slate-200 grid md:grid-cols-3 gap-3 text-xs text-slate-700">
          <div className="bg-slate-50 p-2.5 rounded border border-slate-200">
            <div className="font-bold text-slate-900 mb-1">
              {lang === "hi" ? "1. Google Drive नियम-पुस्तिका" : "1. Google Drive Rulebook"}
            </div>
            <p>
              {lang === "hi"
                ? "मास्टर नियम-पुस्तिका और 150-नाडियांश तालिका Google Drive से सुरक्षित (read-only) रूप से सिंक होती है।"
                : "Google Drive stores the authoritative 17-part master rulebook and 150-row Nadi Amsha table."}
            </p>
          </div>
          <div className="bg-slate-50 p-2.5 rounded border border-slate-200">
            <div className="font-bold text-slate-900 mb-1">
              {lang === "hi" ? "2. Python खगोलीय गणित इंजन" : "2. Python Math Engine"}
            </div>
            <p>
              {lang === "hi"
                ? "Swiss Ephemeris (लाहिड़ी अयनांश) से सभी ग्रह अंश, 8 विशेष मॉड्यूल, दशा और नवतारा सटीक रूप से निकाले जाते हैं।"
                : "Python deterministically calculates exact star positions, 8 special modules, Dasha, and Navatara—no guessing."}
            </p>
          </div>
          <div className="bg-slate-50 p-2.5 rounded border border-slate-200">
            <div className="font-bold text-slate-900 mb-1">
              {lang === "hi" ? "3. सुरक्षित हिंदी रिपोर्ट" : "3. Structured Hindi Report"}
            </div>
            <p>
              {lang === "hi"
                ? "सत्यापित JSON के आधार पर 26-चरणीय हिंदी रिपोर्ट बनती है—बिना किसी उपाय/रत्न की सलाह के और अनिवार्य परामर्श नोट के साथ।"
                : "AI writes the 26-part Hindi report strictly from verified JSON while keeping all safety & remedy boundaries intact."}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
