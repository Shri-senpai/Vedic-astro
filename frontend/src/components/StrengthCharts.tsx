"use client";

import React from "react";

interface ShadbalaRow {
  planet_hi: string;
  computable_total_virupas: number;
  required_virupas: number;
}

interface BhavabalaRow {
  house: number;
  sign_hi: string;
  relative_strength: number;
}

export function ShadbalaChart({ data }: { data: ShadbalaRow[] }) {
  const maxVal = Math.max(...data.map((d) => Math.max(d.computable_total_virupas, d.required_virupas)), 450);

  return (
    <div className="bg-white border border-slate-300 p-4 rounded">
      <h4 className="font-semibold text-sm mb-3 text-slate-900">षड्बल तुलनात्मक ग्राफ (उपलब्ध घटक बनाम अपेक्षित बल)</h4>
      <div className="space-y-2">
        {data.map((row) => {
          const pct = Math.min(100, (row.computable_total_virupas / maxVal) * 100);
          const reqPct = Math.min(100, (row.required_virupas / maxVal) * 100);
          return (
            <div key={row.planet_hi} className="text-xs">
              <div className="flex justify-between mb-0.5">
                <span className="font-medium">{row.planet_hi}</span>
                <span className="text-slate-600">
                  {row.computable_total_virupas} / {row.required_virupas} विरूप
                </span>
              </div>
              <div className="relative h-3 bg-slate-100 border border-slate-300">
                <div className="h-full bg-slate-800" style={{ width: `${pct}%` }} />
                <div
                  className="absolute top-0 bottom-0 w-0.5 bg-red-600"
                  style={{ left: `${reqPct}%` }}
                  title={`अपेक्षित: ${row.required_virupas}`}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function BhavabalaChart({ data }: { data: BhavabalaRow[] }) {
  return (
    <div className="bg-white border border-slate-300 p-4 rounded">
      <h4 className="font-semibold text-sm mb-3 text-slate-900">भावबल तुलनात्मक ग्राफ (12 भाव)</h4>
      <div className="grid grid-cols-12 gap-1 items-end h-32 pt-4 border-b border-slate-300">
        {data.map((row) => (
          <div key={row.house} className="flex flex-col items-center h-full justify-end">
            <div
              className="w-full bg-slate-700"
              style={{ height: `${Math.min(100, row.relative_strength)}%` }}
              title={`भाव ${row.house} (${row.sign_hi}): ${row.relative_strength}`}
            />
            <span className="text-[10px] mt-1 font-medium">{row.house}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
