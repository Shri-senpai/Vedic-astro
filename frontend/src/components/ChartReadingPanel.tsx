"use client";

import React, { useState } from "react";

interface ChartReadingPanelProps {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  calc: any;
  selectedHouse: number | null;
  onSelectHouse: (house: number) => void;
  lang: "en" | "hi";
}

export default function ChartReadingPanel({
  calc,
  selectedHouse,
  onSelectHouse,
  lang,
}: ChartReadingPanelProps) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const bodiesList: any[] = Object.values(calc.natal.bodies);
  const [selectedPlanet, setSelectedPlanet] = useState<string>("Ascendant");

  // Compute conjunctions (houses with 2+ planets)
  const houseMap: Record<number, string[]> = {};
  for (const b of bodiesList) {
    if (b.name === "Ascendant") continue;
    if (!houseMap[b.house]) houseMap[b.house] = [];
    houseMap[b.house].push(b.name_hi);
  }
  const conjunctions = Object.entries(houseMap)
    .filter(([, list]) => list.length >= 2)
    .map(([h, list]) => `भाव ${h}: ${list.join(" + ")}`);

  // Compute key 8-module hits
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const moduleHits: string[] = [];
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  for (const m of Object.values(calc.special_modules) as any[]) {
    const hits: string[] = [];
    if (m.parashari_vish_navamsha) hits.push("पाराशरी विष");
    if (m.sarpa_bhujanga_vish_navamsha) hits.push("सर्प विष");
    if (m.gridhra_vish_navamsha) hits.push("गृध्र विष");
    if (m.shukara_varaha_vish_navamsha) hits.push("शूकर विष");
    if (m.deva_keralam_nadi_amsha?.is_special_vish) {
      hits.push(`देव केरलम (${m.deva_keralam_nadi_amsha.name})`);
    }
    if (m.nishakara_nadi_amsha) hits.push("निशाकर");
    if (m.pushkara_bhaga?.status !== "लागू नहीं") hits.push(m.pushkara_bhaga.status);
    if (m.pushkara_navamsha) hits.push("पुष्कर नवमांश");
    if (hits.length > 0) {
      moduleHits.push(`${m.name_hi}: ${hits.join(", ")}`);
    }
  }

  const activeHouse = selectedHouse || 1;
  const housePlanets = bodiesList.filter((b) => b.name !== "Ascendant" && b.house === activeHouse);
  const houseBhava = calc.strength?.bhavabala?.find((x: { house: number }) => x.house === activeHouse);
  const inspBody = calc.natal.bodies[selectedPlanet];
  const inspMod = calc.special_modules[selectedPlanet];

  return (
    <div className="bg-slate-50 border border-slate-200 rounded-lg p-4 space-y-4 text-xs">
      <div>
        <h4 className="text-sm font-bold text-slate-900">
          Chart Reading (सरल समझ)
        </h4>
        <p className="text-slate-600 mt-0.5">
          {lang === "hi"
            ? "किसी भी भाव (1–12) पर क्लिक करें या नीचे ग्रह चुनकर सटीक विवरण देखें।"
            : "Click any house (1–12) on the chart or pick a planet below to inspect exact values."}
        </p>
      </div>

      {/* Quick Conjunctions & Module Hits */}
      <div className="grid sm:grid-cols-2 gap-2.5">
        <div className="bg-white border border-slate-200 rounded p-2.5">
          <div className="font-semibold text-slate-900 mb-1">प्रमुख युतियाँ (Conjunctions)</div>
          <p className="text-slate-700">
            {conjunctions.length ? conjunctions.join(" | ") : "कोई बहु-ग्रह युति नहीं"}
          </p>
        </div>
        <div className="bg-white border border-slate-200 rounded p-2.5">
          <div className="font-semibold text-slate-900 mb-1">8 विशेष मॉड्यूल संकेत</div>
          <p className="text-slate-700">
            {moduleHits.length ? moduleHits.slice(0, 4).join(" • ") : "कोई विशेष विष/पुष्कर स्थिति नहीं"}
          </p>
        </div>
      </div>

      {/* Selected House Inspector */}
      <div className="bg-white border border-slate-200 rounded p-3">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
          <span className="font-bold text-slate-900">
            चयनित भाव #{activeHouse} ({houseBhava?.sign_hi || ""})
          </span>
          <div className="flex flex-wrap gap-1">
            {Array.from({ length: 12 }, (_, i) => i + 1).map((h) => (
              <button
                key={h}
                type="button"
                onClick={() => onSelectHouse(h)}
                className={`w-5 h-5 rounded text-[10px] font-semibold ${
                  activeHouse === h
                    ? "bg-slate-900 text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {h}
              </button>
            ))}
          </div>
        </div>
        <p className="text-slate-700">
          <strong>भावेश:</strong> {houseBhava?.lord_hi} (भाव {houseBhava?.lord_house} में स्थित) •{" "}
          <strong>स्थित ग्रह:</strong>{" "}
          {housePlanets.length ? housePlanets.map((p) => `${p.name_hi} (${p.dms})`).join(", ") : "रिक्त"}
        </p>
      </div>

      {/* Interactive Planet Inspector */}
      <div className="bg-white border border-slate-200 rounded p-3 space-y-2">
        <div className="font-bold text-slate-900">ग्रह / लग्न निरीक्षक (Planet Inspector)</div>
        <div className="flex flex-wrap gap-1">
          {bodiesList.map((b) => (
            <button
              key={b.name}
              type="button"
              onClick={() => setSelectedPlanet(b.name)}
              className={`px-2 py-1 rounded text-[11px] font-medium ${
                selectedPlanet === b.name
                  ? "bg-slate-900 text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {b.name_hi}
            </button>
          ))}
        </div>
        {inspBody && inspMod && (
          <div className="pt-1 border-t border-slate-100 text-slate-700 space-y-0.5">
            <div>
              <strong>{inspBody.name_hi}:</strong> {inspBody.sign_hi} {inspBody.dms} • भाव {inspBody.house} •{" "}
              नक्षत्र: {inspBody.nakshatra.hi} (चरण {inspBody.nakshatra.pada})
            </div>
            <div>
              <strong>D9 नवमांश:</strong> {inspBody.d9_sign_hi} (भाव {inspBody.d9_house}) •{" "}
              <strong>अवस्था:</strong> {inspBody.dignity} {inspBody.retrograde ? "• वक्री" : ""}{" "}
              {inspBody.combust ? "• अस्त" : ""}
            </div>
            <div>
              <strong>नाडियांश:</strong> {inspMod.deva_keralam_nadi_amsha.name} (#{inspMod.deva_keralam_nadi_amsha.number}) •{" "}
              <strong>पुष्कर भाग:</strong> {inspMod.pushkara_bhaga.status}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
