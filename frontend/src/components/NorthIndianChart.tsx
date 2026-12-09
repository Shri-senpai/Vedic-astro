"use client";

import React from "react";

interface ChartPlanet {
  name: string;
  abbr_hi: string;
  house: number;
  retrograde?: boolean;
}

interface NorthIndianChartProps {
  title: string;
  ascSignIndex: number;
  planets: ChartPlanet[];
  selectedHouse?: number | null;
  onSelectHouse?: (house: number) => void;
}

// House center coordinates in a 300x300 North Indian diamond chart
const HOUSE_COORDS: Record<number, { x: number; y: number; signX: number; signY: number }> = {
  1: { x: 150, y: 78, signX: 150, signY: 38 },
  2: { x: 75, y: 38, signX: 75, signY: 20 },
  3: { x: 35, y: 75, signX: 18, signY: 75 },
  4: { x: 78, y: 150, signX: 38, signY: 150 },
  5: { x: 35, y: 225, signX: 18, signY: 225 },
  6: { x: 75, y: 262, signX: 75, signY: 284 },
  7: { x: 150, y: 222, signX: 150, signY: 262 },
  8: { x: 225, y: 262, signX: 225, signY: 284 },
  9: { x: 265, y: 225, signX: 282, signY: 225 },
  10: { x: 222, y: 150, signX: 262, signY: 150 },
  11: { x: 265, y: 75, signX: 282, signY: 75 },
  12: { x: 225, y: 38, signX: 225, signY: 20 },
};

export default function NorthIndianChart({
  title,
  ascSignIndex,
  planets,
  selectedHouse,
  onSelectHouse,
}: NorthIndianChartProps) {
  const byHouse: Record<number, string[]> = {};
  for (let h = 1; h <= 12; h++) byHouse[h] = [];

  for (const p of planets) {
    if (p.name === "Ascendant") continue;
    const label = p.retrograde && p.name !== "Rahu" && p.name !== "Ketu" ? `${p.abbr_hi}(व)` : p.abbr_hi;
    if (byHouse[p.house]) byHouse[p.house].push(label);
  }

  return (
    <div className="bg-white border border-black p-3 rounded-sm inline-block">
      <div className="text-center font-semibold text-sm text-black mb-2">{title}</div>
      <svg viewBox="0 0 300 300" className="w-64 h-64 bg-white">
        {/* Outer square */}
        <rect x="2" y="2" width="296" height="296" fill="#ffffff" stroke="#000000" strokeWidth="1.5" />
        {/* Diagonals */}
        <line x1="2" y1="2" x2="298" y2="298" stroke="#000000" strokeWidth="1.2" />
        <line x1="298" y1="2" x2="2" y2="298" stroke="#000000" strokeWidth="1.2" />
        {/* Inner diamond */}
        <polygon points="150,2 298,150 150,298 2,150" fill="none" stroke="#000000" strokeWidth="1.2" />

        {/* House sign numbers & planets */}
        {Array.from({ length: 12 }, (_, idx) => {
          const house = idx + 1;
          const signNum = ((ascSignIndex - 1 + idx) % 12) + 1;
          const pos = HOUSE_COORDS[house];
          const pList = byHouse[house];

          const isSelected = selectedHouse === house;

          return (
            <g
              key={house}
              onClick={() => onSelectHouse?.(house)}
              className={onSelectHouse ? "cursor-pointer" : ""}
            >
              {isSelected && (
                <circle
                  cx={pos.x}
                  cy={pos.y}
                  r="24"
                  fill="rgba(15, 23, 42, 0.08)"
                  stroke="#0f172a"
                  strokeWidth="1"
                  strokeDasharray="2,2"
                />
              )}
              <text
                x={pos.signX}
                y={pos.signY}
                textAnchor="middle"
                dominantBaseline="middle"
                fontSize="10"
                fill="#000000"
                fontWeight="bold"
              >
                {signNum}
              </text>
              <text
                x={pos.x}
                y={pos.y}
                textAnchor="middle"
                dominantBaseline="middle"
                fontSize="11"
                fill="#000000"
                fontWeight={isSelected ? "bold" : "normal"}
              >
                {pList.join(" ")}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
