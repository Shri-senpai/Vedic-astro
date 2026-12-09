"use client";

import React, { useState } from "react";
import NorthIndianChart from "@/components/NorthIndianChart";
import { BhavabalaChart, ShadbalaChart } from "@/components/StrengthCharts";
import HowItWorksDrawer from "@/components/HowItWorksDrawer";
import TermTooltip from "@/components/TermTooltip";
import ChartReadingPanel from "@/components/ChartReadingPanel";

interface ReportDashboardProps {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  calc: any;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  aiReport: any;
  lang: "en" | "hi";
  onDownloadMarkdown: () => void;
}

const TABS = [
  { id: "overview", label: "सारांश (Overview)" },
  { id: "charts", label: "कुंडली एवं वर्ग (Charts & Vargas)" },
  { id: "dasha_transits", label: "दशा एवं गोचर (Dasha & Transits)" },
  { id: "modules", label: "8 मॉड्यूल एवं संघातिक" },
  { id: "strength_life", label: "बल, मारकेश एवं 12 क्षेत्र" },
  { id: "navatara", label: "दैनिक नवतारा" },
  { id: "full_report", label: "पूर्ण हिंदी रिपोर्ट" },
] as const;

type TabId = (typeof TABS)[number]["id"];

const VARGAS = ["D1", "D9", "D2", "D3", "D4", "D7", "D10", "D12", "D16", "D20", "D24", "D30", "D60"];

export default function ReportDashboard({
  calc,
  aiReport,
  lang,
  onDownloadMarkdown,
}: ReportDashboardProps) {
  const [subTab, setSubTab] = useState<TabId>("overview");
  const [selectedVarga, setSelectedVarga] = useState<string>("D10");
  const [selectedHouse, setSelectedHouse] = useState<number | null>(1);
  const [copied, setCopied] = useState(false);

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const bodiesList: any[] = Object.values(calc.natal.bodies);
  const asc = calc.natal.bodies.Ascendant;
  const moon = calc.natal.bodies.Moon;

  const handleCopyReport = async () => {
    if (!aiReport?.report_markdown) return;
    await navigator.clipboard.writeText(aiReport.report_markdown);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadJson = () => {
    const blob = new Blob([JSON.stringify(calc, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `vedic-calc-${calc.meta.full_name || "report"}-${calc.meta.report_year}-${calc.meta.report_month}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // Build planet list for selected divisional chart
  const vargaData = calc.natal.divisional_charts?.[selectedVarga];
  const vargaPlanets = vargaData
    ? bodiesList.map((b) => ({
        name: b.name,
        abbr_hi: b.abbr_hi,
        house: vargaData.planets[b.name]?.house || 1,
        retrograde: b.retrograde,
      }))
    : [];

  return (
    <div className="space-y-4">
      {/* Top Export & Reliability Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 no-print">
        <div className="flex items-center gap-2 text-xs">
          <span className="px-2.5 py-1 rounded bg-slate-900 text-white font-semibold">
            {calc.meta.full_name} • {calc.meta.report_month}/{calc.meta.report_year}
          </span>
          <span
            className={`px-2.5 py-1 rounded font-semibold ${
              calc.meta.time_reliability === "Exact"
                ? "bg-emerald-100 text-emerald-800"
                : "bg-amber-100 text-amber-800"
            }`}
          >
            समय विश्वसनीयता: {calc.meta.time_reliability}
          </span>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={handleCopyReport}
            className="px-3 py-1.5 border border-slate-300 bg-white rounded text-xs font-medium hover:bg-slate-50"
          >
            {copied ? "कॉपी हो गया ✓" : "रिपोर्ट कॉपी करें"}
          </button>
          <button
            onClick={onDownloadMarkdown}
            className="px-3 py-1.5 border border-slate-300 bg-white rounded text-xs font-medium hover:bg-slate-50"
          >
            Markdown डाउनलोड
          </button>
          <button
            onClick={handleDownloadJson}
            className="px-3 py-1.5 border border-slate-300 bg-white rounded text-xs font-medium hover:bg-slate-50"
          >
            JSON डाउनलोड
          </button>
          <button
            onClick={() => window.print()}
            className="px-3 py-1.5 bg-slate-900 text-white rounded text-xs font-medium hover:bg-slate-800"
          >
            Print / PDF
          </button>
        </div>
      </div>

      {/* AstroSage-Style Sub-Navigation Tabs */}
      <div className="flex flex-wrap gap-1.5 bg-white p-2 rounded-xl border border-stone-200 shadow-sm no-print">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setSubTab(t.id)}
            className={`px-3.5 py-1.5 text-xs font-semibold rounded-lg transition ${
              subTab === t.id
                ? "bg-amber-600 text-white shadow-sm"
                : "text-slate-700 hover:bg-stone-100"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* TAB 1: OVERVIEW & PANCHANG */}
      {subTab === "overview" && (
        <div className="space-y-4">
          <div className="grid md:grid-cols-4 gap-3">
            <div className="bg-white border border-slate-200 rounded-lg p-4">
              <div className="text-xs text-slate-500">लग्न (Ascendant)</div>
              <div className="text-lg font-bold">{asc.sign_hi}</div>
              <div className="text-xs text-slate-600">{asc.dms} • {asc.nakshatra.hi} ({asc.nakshatra.pada})</div>
            </div>
            <div className="bg-white border border-slate-200 rounded-lg p-4">
              <div className="text-xs text-slate-500">चंद्र राशि (Moon Sign)</div>
              <div className="text-lg font-bold">{moon.sign_hi}</div>
              <div className="text-xs text-slate-600">{moon.dms} • {moon.nakshatra.hi} ({moon.nakshatra.pada})</div>
            </div>
            <div className="bg-white border border-slate-200 rounded-lg p-4">
              <div className="text-xs text-slate-500">जन्म पंचांग (Panchang)</div>
              <div className="text-sm font-bold">{calc.panchang?.tithi}</div>
              <div className="text-xs text-slate-600">
                {calc.panchang?.vara} • योग: {calc.panchang?.yoga} • करण: {calc.panchang?.karana}
              </div>
            </div>
            <div className="bg-white border border-slate-200 rounded-lg p-4">
              <div className="text-xs text-slate-500">लाहिड़ी <TermTooltip term="अयनांश" lang={lang} /></div>
              <div className="text-lg font-bold">{calc.natal.ayanamsa_lahiri}°</div>
              <div className="text-xs text-slate-600">निरयन • Whole Sign • Mean Node</div>
            </div>
          </div>
          {calc.explanation_steps?.sky_setup && (
            <HowItWorksDrawer
              titleEn={calc.explanation_steps.sky_setup.title_en}
              titleHi={calc.explanation_steps.sky_setup.title_hi}
              steps={calc.explanation_steps.sky_setup.steps}
              lang={lang}
            />
          )}
        </div>
      )}

      {/* TAB 2: CHARTS & VARGAS */}
      {subTab === "charts" && (
        <div className="space-y-4">
          <div className="bg-white border border-slate-200 rounded-lg p-5">
            <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
              <h3 className="text-base font-bold">
                उत्तर भारतीय कुंडली एवं <TermTooltip term="नवमांश" lang={lang} /> / वर्ग चार्ट
              </h3>
              <div className="flex items-center gap-2 text-xs">
                <span className="font-semibold">तीसरा वर्ग चुनें:</span>
                <select
                  value={selectedVarga}
                  onChange={(e) => setSelectedVarga(e.target.value)}
                  className="border border-slate-300 rounded px-2 py-1"
                >
                  {VARGAS.filter((v) => v !== "D1" && v !== "D9").map((v) => (
                    <option key={v} value={v}>{v}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="flex flex-wrap gap-6 justify-center">
              <NorthIndianChart
                title="D1 जन्मकुंडली"
                ascSignIndex={calc.natal.ascendant_sign}
                selectedHouse={selectedHouse}
                onSelectHouse={setSelectedHouse}
                planets={bodiesList.map((b) => ({
                  name: b.name, abbr_hi: b.abbr_hi, house: b.house, retrograde: b.retrograde,
                }))}
              />
              <NorthIndianChart
                title="D9 नवमांश कुंडली"
                ascSignIndex={asc.d9_sign_index}
                selectedHouse={selectedHouse}
                onSelectHouse={setSelectedHouse}
                planets={bodiesList.map((b) => ({
                  name: b.name, abbr_hi: b.abbr_hi, house: b.d9_house, retrograde: b.retrograde,
                }))}
              />
              {vargaData && (
                <NorthIndianChart
                  title={`${selectedVarga} वर्ग कुंडली`}
                  ascSignIndex={vargaData.asc_sign_index}
                  selectedHouse={selectedHouse}
                  onSelectHouse={setSelectedHouse}
                  planets={vargaPlanets}
                />
              )}
            </div>
            <div className="mt-4">
              <ChartReadingPanel
                calc={calc}
                selectedHouse={selectedHouse}
                onSelectHouse={setSelectedHouse}
                lang={lang}
              />
            </div>
            {calc.explanation_steps?.sky_setup && (
              <HowItWorksDrawer
                titleEn={calc.explanation_steps.sky_setup.title_en}
                titleHi={calc.explanation_steps.sky_setup.title_hi}
                steps={calc.explanation_steps.sky_setup.steps}
                lang={lang}
              />
            )}
          </div>

          {/* Complete Planet Position Table */}
          <div className="bg-white border border-slate-200 rounded-lg p-5 overflow-x-auto">
            <h3 className="text-base font-bold mb-3">संपूर्ण ग्रह स्थिति सारणी (Planet Positions)</h3>
            <table className="w-full text-xs text-left border-collapse">
              <thead className="bg-slate-100">
                <tr>
                  <th className="p-2 border">ग्रह</th>
                  <th className="p-2 border">राशि</th>
                  <th className="p-2 border">अंश</th>
                  <th className="p-2 border">भाव</th>
                  <th className="p-2 border">नक्षत्र (चरण)</th>
                  <th className="p-2 border">D9 राशि</th>
                  <th className="p-2 border">स्थिति (वक्री/अस्त)</th>
                  <th className="p-2 border">बल/अवस्था</th>
                </tr>
              </thead>
              <tbody>
                {bodiesList.map((b) => (
                  <tr key={b.name} className="hover:bg-slate-50">
                    <td className="p-2 border font-semibold">{b.name_hi}</td>
                    <td className="p-2 border">{b.sign_hi}</td>
                    <td className="p-2 border font-mono">{b.dms}</td>
                    <td className="p-2 border">{b.house}</td>
                    <td className="p-2 border">{b.nakshatra.hi} ({b.nakshatra.pada})</td>
                    <td className="p-2 border">{b.d9_sign_hi} {b.vargottama ? "(वर्गोत्तम)" : ""}</td>
                    <td className="p-2 border">
                      {b.retrograde ? "वक्री " : "मार्गी "}
                      {b.combust ? "• अस्त" : ""}
                    </td>
                    <td className="p-2 border">{b.dignity}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 3: DASHA & TRANSITS */}
      {subTab === "dasha_transits" && (
        <div className="space-y-4">
          <div className="bg-white border border-slate-200 rounded-lg p-5">
            <h3 className="text-base font-bold mb-3">विम्शोत्तरी दशा (रिपोर्ट माह में सक्रिय)</h3>
            <div className="space-y-2 text-xs">
              {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
              {calc.dasha.active_in_month.map((d: any, i: number) => (
                <div key={i} className="p-2.5 bg-slate-50 border border-slate-200 rounded flex flex-wrap justify-between">
                  <span className="font-semibold">{d.mahadasha_hi} → {d.antardasha_hi} → {d.pratyantardasha_hi}</span>
                  <span className="text-slate-600">{d.start_local} से {d.end_local}</span>
                </div>
              ))}
            </div>
            {calc.explanation_steps?.dasha && (
              <HowItWorksDrawer
                titleEn={calc.explanation_steps.dasha.title_en}
                titleHi={calc.explanation_steps.dasha.title_hi}
                steps={calc.explanation_steps.dasha.steps}
                lang={lang}
              />
            )}
          </div>

          <div className="bg-white border border-slate-200 rounded-lg p-5 overflow-x-auto">
            <h3 className="text-base font-bold mb-3">मासिक ग्रह गोचर सारणी (Monthly Transits)</h3>
            <table className="w-full text-xs text-left border-collapse">
              <thead className="bg-slate-100">
                <tr>
                  <th className="p-2 border">ग्रह</th>
                  <th className="p-2 border">प्रारंभ राशि</th>
                  <th className="p-2 border">अंत राशि</th>
                  <th className="p-2 border">नक्षत्र</th>
                  <th className="p-2 border">लग्न से भाव</th>
                  <th className="p-2 border">चंद्र से भाव</th>
                  <th className="p-2 border">गति</th>
                  <th className="p-2 border">राशि परिवर्तन</th>
                </tr>
              </thead>
              <tbody>
                {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                {calc.transits.map((t: any) => (
                  <tr key={t.planet} className="hover:bg-slate-50">
                    <td className="p-2 border font-semibold">{t.planet_hi}</td>
                    <td className="p-2 border">{t.start_sign_hi}</td>
                    <td className="p-2 border">{t.end_sign_hi}</td>
                    <td className="p-2 border">{t.nakshatra_start_hi}</td>
                    <td className="p-2 border">{t.house_from_lagna}</td>
                    <td className="p-2 border">{t.house_from_moon}</td>
                    <td className="p-2 border">{t.retrograde_status}</td>
                    <td className="p-2 border">{t.sign_changes.length ? t.sign_changes.join(", ") : "कोई नहीं"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* TAB 4: 8 SPECIAL MODULES & SANGHATIKA */}
      {subTab === "modules" && (
        <div className="space-y-4">
          <div className="bg-white border border-slate-200 rounded-lg p-5 overflow-x-auto">
            <h3 className="text-base font-bold mb-3">
              अष्ट विशेष वैदिक ज्योतिषीय गणना (<TermTooltip term="नाडियांश" lang={lang} /> • <TermTooltip term="पुष्कर भाग" lang={lang} />)
            </h3>
            <table className="w-full text-xs text-left border-collapse">
              <thead className="bg-slate-100">
                <tr>
                  <th className="p-2 border">ग्रह/लग्न</th>
                  <th className="p-2 border">राशि एवं अंश</th>
                  <th className="p-2 border">पाराशरी विष</th>
                  <th className="p-2 border">सर्प/भुजंग</th>
                  <th className="p-2 border">गृध्र</th>
                  <th className="p-2 border">शूकर/वराह</th>
                  <th className="p-2 border">देव केरलम नाडियांश</th>
                  <th className="p-2 border">निशाकर</th>
                  <th className="p-2 border">पुष्कर भाग</th>
                  <th className="p-2 border">पुष्कर नवमांश</th>
                </tr>
              </thead>
              <tbody>
                {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                {Object.values(calc.special_modules).map((m: any) => (
                  <tr key={m.name} className="hover:bg-slate-50">
                    <td className="p-2 border font-semibold">{m.name_hi}</td>
                    <td className="p-2 border">{m.sign_hi} {m.dms}</td>
                    <td className="p-2 border">{m.parashari_vish_navamsha ? "हाँ" : "नहीं"}</td>
                    <td className="p-2 border">{m.sarpa_bhujanga_vish_navamsha ? "हाँ" : "नहीं"}</td>
                    <td className="p-2 border">{m.gridhra_vish_navamsha ? "हाँ" : "नहीं"}</td>
                    <td className="p-2 border">{m.shukara_varaha_vish_navamsha ? "हाँ" : "नहीं"}</td>
                    <td className={`p-2 border ${m.deva_keralam_nadi_amsha.is_special_vish ? "bg-red-50 font-bold text-red-800" : ""}`}>
                      {m.deva_keralam_nadi_amsha.name} ({m.deva_keralam_nadi_amsha.number})
                    </td>
                    <td className="p-2 border">{m.nishakara_nadi_amsha ? "हाँ" : "नहीं"}</td>
                    <td className="p-2 border">{m.pushkara_bhaga.status}</td>
                    <td className="p-2 border">{m.pushkara_navamsha ? "हाँ" : "नहीं"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {calc.explanation_steps?.special_modules && (
              <HowItWorksDrawer
                titleEn={calc.explanation_steps.special_modules.title_en}
                titleHi={calc.explanation_steps.special_modules.title_hi}
                groups={calc.explanation_steps.special_modules.groups}
                lang={lang}
              />
            )}
          </div>

          <div className="bg-white border border-slate-200 rounded-lg p-5">
            <h3 className="text-base font-bold mb-3">
              16वाँ <TermTooltip term="संघातिक" lang={lang} /> नक्षत्र (27 बनाम 28 नक्षत्र पद्धति)
            </h3>
            <div className="grid md:grid-cols-2 gap-4 text-xs">
              <div className="p-3 bg-slate-50 border border-slate-200 rounded">
                <div className="font-bold mb-1">27 नक्षत्र पद्धति (अभिजित रहित)</div>
                <p>जन्म नक्षत्र: {calc.sanghatika.method_27.birth_nakshatra.hi} → 16वाँ: <strong>{calc.sanghatika.method_27.sanghatika_16th.hi}</strong></p>
              </div>
              <div className="p-3 bg-slate-50 border border-slate-200 rounded">
                <div className="font-bold mb-1">28 नक्षत्र पद्धति (अभिजित सहित)</div>
                <p>जन्म नक्षत्र: {calc.sanghatika.method_28.birth_nakshatra.hi} → 16वाँ: <strong>{calc.sanghatika.method_28.sanghatika_16th.hi}</strong></p>
              </div>
            </div>
            {calc.explanation_steps?.sanghatika && (
              <HowItWorksDrawer
                titleEn={calc.explanation_steps.sanghatika.title_en}
                titleHi={calc.explanation_steps.sanghatika.title_hi}
                steps={calc.explanation_steps.sanghatika.steps}
                lang={lang}
              />
            )}
          </div>
        </div>
      )}

      {/* TAB 5: STRENGTHS, MARAKESHA & 12 LIFE AREAS */}
      {subTab === "strength_life" && (
        <div className="space-y-4">
          <div className="bg-white border border-slate-200 rounded-lg p-5">
            <div className="grid md:grid-cols-2 gap-4">
              <ShadbalaChart data={calc.strength.shadbala} />
              <BhavabalaChart data={calc.strength.bhavabala} />
            </div>
            <div className="mt-4 grid md:grid-cols-2 gap-4 text-xs">
              <div className="p-3 bg-slate-50 border border-slate-200 rounded">
                <div className="font-bold mb-1">उपयोगकर्ता की विशेष <TermTooltip term="मारकेश" lang={lang} /> पद्धति ({`{2,3,6,7,8,11,12}`})</div>
                {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                {calc.marakesha.user_special_method.map((m: any) => (
                  <div key={m.planet} className="flex justify-between">
                    <span>{m.planet_hi} (भाव: {m.target_houses_owned.join(",") || "कोई नहीं"})</span>
                    <span className={m.is_strong_marakesha ? "font-bold text-red-700" : ""}>
                      गिनती: {m.ownership_count} {m.is_strong_marakesha ? "(प्रबल)" : ""}
                    </span>
                  </div>
                ))}
              </div>
              <div className="p-3 bg-slate-50 border border-slate-200 rounded">
                <div className="font-bold mb-1">पाराशरी मारक पद्धति</div>
                <p>द्वितीयेश: {calc.marakesha.parashari_method.second_house_lord}</p>
                <p>सप्तमेश: {calc.marakesha.parashari_method.seventh_house_lord}</p>
                <p className="mt-1 font-semibold">प्रमुख पाराशरी मारक: {calc.marakesha.parashari_method.primary_parashari_marakas.join(", ")}</p>
              </div>
            </div>
            {calc.explanation_steps?.strength_maraka && (
              <HowItWorksDrawer
                titleEn={calc.explanation_steps.strength_maraka.title_en}
                titleHi={calc.explanation_steps.strength_maraka.title_hi}
                steps={calc.explanation_steps.strength_maraka.steps}
                lang={lang}
              />
            )}
          </div>

          <div className="bg-white border border-slate-200 rounded-lg p-5">
            <h3 className="text-base font-bold mb-3">बारह जीवन क्षेत्रों का मासिक फलादेश आधार (12 Life Areas)</h3>
            <div className="grid md:grid-cols-3 gap-3">
              {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
              {(calc.life_areas || []).map((area: any, idx: number) => (
                <div key={idx} className="p-3 bg-slate-50 border border-slate-200 rounded text-xs space-y-1">
                  <div className="font-bold text-slate-900">{area.title_hi}</div>
                  <div className="text-slate-500">{area.title_en} • {area.focus}</div>
                  <div><strong>भाव {area.house}:</strong> {area.house_sign_hi} (स्वामी: {area.house_lord_hi})</div>
                  <div><strong>जन्म ग्रह:</strong> {area.natal_occupants.length ? area.natal_occupants.join(", ") : "रिक्त"}</div>
                  <div><strong>मासिक गोचर:</strong> {area.monthly_transiting_planets.length ? area.monthly_transiting_planets.join(", ") : "कोई नहीं"}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB 6: DAILY NAVATARA */}
      {subTab === "navatara" && (
        <div className="bg-white border border-slate-200 rounded-lg p-5 overflow-x-auto">
          <h3 className="text-base font-bold mb-3">
            दैनिक <TermTooltip term="नवतारा" lang={lang} /> एवं कार्य-विशेष अनुकूलता (प्रतिशत रहित)
          </h3>
          <div className="max-h-96 overflow-y-auto">
            <table className="w-full text-xs text-left border-collapse">
              <thead className="bg-slate-100 sticky top-0">
                <tr>
                  <th className="p-2 border">तारीख</th>
                  <th className="p-2 border">समय</th>
                  <th className="p-2 border">नक्षत्र</th>
                  <th className="p-2 border">नवतारा</th>
                  <th className="p-2 border">सामान्य</th>
                  <th className="p-2 border">व्यापार</th>
                  <th className="p-2 border">नौकरी</th>
                  <th className="p-2 border">धन</th>
                  <th className="p-2 border">विवाह</th>
                  <th className="p-2 border">यात्रा</th>
                  <th className="p-2 border">शिक्षा</th>
                  <th className="p-2 border">निर्णय</th>
                </tr>
              </thead>
              <tbody>
                {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                {calc.daily_navatara.map((d: any, idx: number) => (
                  <tr key={`${d.date}-${idx}`} className="hover:bg-slate-50">
                    <td className="p-2 border">{d.date}</td>
                    <td className="p-2 border">{d.start_time}-{d.end_time}</td>
                    <td className="p-2 border">{d.nakshatra_hi}</td>
                    <td className="p-2 border">{d.tara_hi}</td>
                    <td className="p-2 border font-semibold">{d.general_category}</td>
                    <td className="p-2 border">{d.tasks.business}</td>
                    <td className="p-2 border">{d.tasks.job}</td>
                    <td className="p-2 border">{d.tasks.finance}</td>
                    <td className="p-2 border">{d.tasks.marriage}</td>
                    <td className="p-2 border">{d.tasks.travel}</td>
                    <td className="p-2 border">{d.tasks.education}</td>
                    <td className="p-2 border">{d.tasks.major_decisions}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {calc.explanation_steps?.navatara && (
            <HowItWorksDrawer
              titleEn={calc.explanation_steps.navatara.title_en}
              titleHi={calc.explanation_steps.navatara.title_hi}
              steps={calc.explanation_steps.navatara.steps}
              lang={lang}
            />
          )}
        </div>
      )}

      {/* TAB 7: FULL HINDI REPORT */}
      {subTab === "full_report" && (
        <div className="bg-white border border-slate-200 rounded-lg p-6">
          <h3 className="text-base font-bold mb-3">संपूर्ण हिंदी मासिक रिपोर्ट (भाग 16–17)</h3>
          <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed text-slate-800">
            {aiReport?.report_markdown}
          </pre>
        </div>
      )}
    </div>
  );
}
