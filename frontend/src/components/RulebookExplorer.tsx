"use client";

import React, { useEffect, useState } from "react";

interface RulePart {
  part: number;
  title: string;
  summary: string;
}

interface DevaRow {
  name: string;
  movable: number;
  fixed: number;
  dual: number;
  special?: boolean;
}

export default function RulebookExplorer({ apiUrl }: { apiUrl: string }) {
  const [parts, setParts] = useState<RulePart[]>([]);
  const [devaRows, setDevaRows] = useState<DevaRow[]>([]);
  const [source, setSource] = useState<string>("local_seed");
  const [syncMsg, setSyncMsg] = useState<string>("");
  const [search, setSearch] = useState<string>("");
  const [syncing, setSyncing] = useState(false);

  const loadRulebook = async () => {
    try {
      const res = await fetch(`${apiUrl}/api/rulebook`);
      if (!res.ok) return;
      const data = await res.json();
      setParts(data.rulebook?.parts || []);
      setSource(data.rulebook?.source || "local_seed");
      setDevaRows(data.deva_keralam_150 || []);
    } catch {
      // ignore if backend not running yet
    }
  };

  useEffect(() => {
    loadRulebook();
  }, []);

  const handleSync = async () => {
    setSyncing(true);
    setSyncMsg("");
    try {
      const res = await fetch(`${apiUrl}/api/admin/sync-drive`, { method: "POST" });
      const data = await res.json();
      if (!res.ok) {
        setSyncMsg(`त्रुटि: ${data.detail || "Sync failed"}`);
      } else {
        setSyncMsg(`स्थिति: ${data.sync_status || "synced"}`);
        await loadRulebook();
      }
    } catch (e: unknown) {
      setSyncMsg(`कनेक्शन त्रुटि: ${e instanceof Error ? e.message : String(e)}`);
    } finally {
      setSyncing(false);
    }
  };

  const filteredDeva = devaRows.filter((r) =>
    r.name.toLowerCase().includes(search.toLowerCase()) ||
    String(r.movable).includes(search) ||
    String(r.fixed).includes(search) ||
    String(r.dual).includes(search)
  );

  return (
    <div className="space-y-6">
      <div className="bg-white border border-slate-200 rounded-lg p-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-slate-900">Google Drive नियम-पुस्तिका एवं देव केरलम संदर्भ</h2>
          <p className="text-sm text-slate-600">वर्तमान स्रोत: <span className="font-mono font-semibold">{source}</span></p>
          {syncMsg && <p className="text-xs text-amber-700 mt-1">{syncMsg}</p>}
        </div>
        <button
          onClick={handleSync}
          disabled={syncing}
          className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded hover:bg-slate-800 disabled:opacity-50"
        >
          {syncing ? "सिंक हो रहा है..." : "Sync from Drive"}
        </button>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg p-5">
        <h3 className="text-base font-bold text-slate-900 mb-3">मास्टर प्रॉम्प्ट के 17 भाग</h3>
        <div className="grid md:grid-cols-2 gap-3">
          {parts.map((p) => (
            <div key={p.part} className="border border-slate-200 rounded p-3 bg-slate-50">
              <div className="font-semibold text-sm text-slate-900">भाग {p.part}: {p.title}</div>
              <p className="text-xs text-slate-600 mt-1">{p.summary}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
          <h3 className="text-base font-bold text-slate-900">देव केरलम 150 नाडियांश तालिका (Mangalaa Fixed = 59)</h3>
          <input
            type="text"
            placeholder="नाम या क्रमांक खोजें..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="border border-slate-300 rounded px-3 py-1.5 text-sm"
          />
        </div>
        <div className="max-h-96 overflow-y-auto border border-slate-200 rounded">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-100 sticky top-0">
              <tr>
                <th className="p-2 border-b">Nadi Amsha</th>
                <th className="p-2 border-b">Movable</th>
                <th className="p-2 border-b">Fixed</th>
                <th className="p-2 border-b">Dual</th>
              </tr>
            </thead>
            <tbody>
              {filteredDeva.map((r, idx) => (
                <tr
                  key={`${r.name}-${idx}`}
                  className={r.special ? "bg-red-50 font-semibold text-red-900" : "hover:bg-slate-50"}
                >
                  <td className="p-2 border-b">{r.name} {r.special ? "(विशेष विष)" : ""}</td>
                  <td className="p-2 border-b">{r.movable}</td>
                  <td className="p-2 border-b">{r.fixed}</td>
                  <td className="p-2 border-b">{r.dual}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
