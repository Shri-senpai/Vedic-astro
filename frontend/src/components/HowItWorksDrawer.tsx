"use client";

import React, { useState } from "react";
import { ChevronDown, ChevronUp, HelpCircle } from "lucide-react";

interface StepItem {
  en: string;
  hi: string;
}

interface GroupItem {
  name_en: string;
  name_hi: string;
  steps: StepItem[];
}

interface HowItWorksDrawerProps {
  titleEn: string;
  titleHi: string;
  steps?: StepItem[];
  groups?: GroupItem[];
  lang: "en" | "hi";
}

export default function HowItWorksDrawer({
  titleEn,
  titleHi,
  steps,
  groups,
  lang,
}: HowItWorksDrawerProps) {
  const [open, setOpen] = useState(false);

  return (
    <div className="mt-3 border border-slate-200 rounded-md bg-slate-50 no-print">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="w-full px-3 py-2 flex items-center justify-between text-left text-xs font-semibold text-slate-700 hover:bg-slate-100 rounded-md"
      >
        <span className="flex items-center gap-1.5">
          <HelpCircle className="w-4 h-4 text-slate-500" />
          {lang === "hi"
            ? `यह गणना कैसे हुई? (सरल व्याख्या) — ${titleHi}`
            : `How was this calculated? (Simple Explanation) — ${titleEn}`}
        </span>
        {open ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
      </button>

      {open && (
        <div className="px-4 pb-3 pt-1 text-xs text-slate-700 space-y-2 border-t border-slate-200">
          {steps && (
            <ul className="list-disc pl-4 space-y-1.5">
              {steps.map((s, i) => (
                <li key={i} className="leading-relaxed">
                  {lang === "hi" ? s.hi : s.en}
                </li>
              ))}
            </ul>
          )}

          {groups && (
            <div className="space-y-2.5">
              {groups.map((g, gi) => (
                <div key={gi} className="bg-white border border-slate-200 rounded p-2.5">
                  <div className="font-semibold text-slate-900 mb-1">
                    {lang === "hi" ? g.name_hi : g.name_en}
                  </div>
                  <ul className="list-disc pl-4 space-y-1">
                    {g.steps.map((s, si) => (
                      <li key={si} className="leading-relaxed">
                        {lang === "hi" ? s.hi : s.en}
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
