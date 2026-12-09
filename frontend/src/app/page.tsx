"use client";

import React, { useState } from "react";
import RulebookExplorer from "@/components/RulebookExplorer";
import BeginnerGuideBanner from "@/components/BeginnerGuideBanner";
import ReportDashboard from "@/components/ReportDashboard";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "https://vedic-astro-0016.onrender.com";

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<"report" | "rulebook">("report");
  const [lang, setLang] = useState<"en" | "hi">("en");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [result, setResult] = useState<any>(null);

  const [form, setForm] = useState({
    full_name: "",
    birth_date: "1995-05-15",
    birth_time: "10:30",
    time_reliability: "Exact",
    birth_place: "New Delhi, India",
    report_month: 12,
    report_year: 2026,
    report_place: "",
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API_URL}/api/report`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...form,
          report_month: Number(form.report_month),
          report_year: Number(form.report_year),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "गणना में त्रुटि हुई");
      setResult(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Backend से संपर्क नहीं हो सका");
    } finally {
      setLoading(false);
    }
  };

  const downloadMarkdown = () => {
    if (!result?.ai_report?.report_markdown) return;
    const blob = new Blob([result.ai_report.report_markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `vedic-report-${form.full_name || "report"}-${form.report_year}-${form.report_month}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const calc = result?.calculations;

  return (
    <div className="min-h-screen bg-stone-50 text-slate-900">
      <header className="bg-white border-b border-stone-200 shadow-sm no-print">
        <div className="max-w-6xl mx-auto px-4 py-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-amber-600 text-white flex items-center justify-center font-bold text-lg shadow-sm">
              ॐ
            </div>
            <div>
              <h1 className="text-lg font-bold text-slate-900 tracking-tight">
                संपूर्ण एकीकृत वैदिक ज्योतिषीय मासिक रिपोर्ट
              </h1>
              <p className="text-xs text-stone-500">
                निरयन • लाहिड़ी अयनांश • विम्शोत्तरी • Mean Node • Whole Sign
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setLang(lang === "en" ? "hi" : "en")}
              className="px-3 py-1.5 text-xs rounded-full border border-stone-300 bg-stone-50 text-slate-700 font-medium hover:bg-stone-100 transition"
              title="Toggle explanation language"
            >
              {lang === "en" ? "व्याख्या: English" : "व्याख्या: हिंदी"}
            </button>
            <button
              onClick={() => setActiveTab("report")}
              className={`px-3.5 py-1.5 text-xs rounded-full font-semibold transition ${
                activeTab === "report"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "bg-stone-100 text-slate-700 hover:bg-stone-200"
              }`}
            >
              मासिक रिपोर्ट
            </button>
            <button
              onClick={() => setActiveTab("rulebook")}
              className={`px-3.5 py-1.5 text-xs rounded-full font-semibold transition ${
                activeTab === "rulebook"
                  ? "bg-slate-900 text-white shadow-sm"
                  : "bg-stone-100 text-slate-700 hover:bg-stone-200"
              }`}
            >
              Rulebook & Drive Explorer
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6">
        {activeTab === "rulebook" ? (
          <RulebookExplorer apiUrl={API_URL} />
        ) : (
          <div className="space-y-6">
            <BeginnerGuideBanner lang={lang} />
            {/* Intake Form */}
            <form onSubmit={handleSubmit} className="bg-white border border-stone-200 rounded-xl shadow-sm p-6 no-print">
              <div className="flex items-center justify-between mb-4 pb-3 border-b border-stone-100">
                <h2 className="text-base font-bold text-slate-900">जातक का जन्म एवं रिपोर्ट विवरण</h2>
                <span className="text-[11px] text-amber-700 bg-amber-50 px-2.5 py-0.5 rounded-full font-medium">
                  * अनिवार्य क्षेत्र
                </span>
              </div>
              <div className="grid md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-semibold mb-1">जातक का पूरा नाम *</label>
                  <input
                    required
                    type="text"
                    value={form.full_name}
                    onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                    placeholder="उदा. राजेश शर्मा"
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">जन्मतिथि *</label>
                  <input
                    required
                    type="date"
                    value={form.birth_date}
                    onChange={(e) => setForm({ ...form, birth_date: e.target.value })}
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">जन्मसमय *</label>
                  <input
                    required
                    type="time"
                    value={form.birth_time}
                    onChange={(e) => setForm({ ...form, birth_time: e.target.value })}
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">जन्मसमय की विश्वसनीयता</label>
                  <select
                    value={form.time_reliability}
                    onChange={(e) => setForm({ ...form, time_reliability: e.target.value })}
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  >
                    <option value="Exact">Exact (सटीक)</option>
                    <option value="Approximate">Approximate (अनुमानित)</option>
                    <option value="Uncertain">Uncertain (संदिग्ध)</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">जन्मस्थान *</label>
                  <input
                    required
                    type="text"
                    value={form.birth_place}
                    onChange={(e) => setForm({ ...form, birth_place: e.target.value })}
                    placeholder="शहर, देश"
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">रिपोर्ट का स्थान (यदि अलग हो)</label>
                  <input
                    type="text"
                    value={form.report_place}
                    onChange={(e) => setForm({ ...form, report_place: e.target.value })}
                    placeholder="वैकल्पिक"
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">रिपोर्ट का महीना (1-12)</label>
                  <input
                    required
                    type="number"
                    min={1}
                    max={12}
                    value={form.report_month}
                    onChange={(e) => setForm({ ...form, report_month: Number(e.target.value) })}
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">रिपोर्ट का वर्ष</label>
                  <input
                    required
                    type="number"
                    min={1900}
                    max={2100}
                    value={form.report_year}
                    onChange={(e) => setForm({ ...form, report_year: Number(e.target.value) })}
                    className="w-full border border-slate-300 rounded px-3 py-2 text-sm"
                  />
                </div>
              </div>
              {error && <p className="text-sm text-red-600 mt-3">{error}</p>}
              <div className="mt-5 flex gap-3">
                <button
                  type="submit"
                  disabled={loading}
                  className="px-6 py-2.5 bg-amber-600 text-white text-sm font-semibold rounded-lg shadow-sm hover:bg-amber-700 disabled:opacity-50 transition"
                >
                  {loading ? "गणना एवं रिपोर्ट तैयार हो रही है..." : "मासिक रिपोर्ट तैयार करें"}
                </button>
              </div>
            </form>

            {calc && (
              <ReportDashboard
                calc={calc}
                aiReport={result.ai_report}
                lang={lang}
                onDownloadMarkdown={downloadMarkdown}
              />
            )}
          </div>
        )}
      </main>
    </div>
  );
}
