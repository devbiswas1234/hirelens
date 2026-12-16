import React from "react";
import { motion } from "framer-motion";

export default function ScoreGauge({ score = 0, size = 176, label = "Match Score" }) {
  const clamped = Math.max(0, Math.min(100, Number(score) || 0));
  const strokeWidth = 12;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;

  const tone =
    clamped >= 75
      ? { stroke: "#10b981", badge: "Strong Alignment", text: "text-emerald-400" }
      : clamped >= 50
        ? { stroke: "#6366f1", badge: "Moderate Alignment", text: "text-indigo-400" }
        : { stroke: "#f59e0b", badge: "Low Alignment", text: "text-amber-400" };

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke="rgba(148,163,184,0.14)"
            strokeWidth={strokeWidth}
            fill="transparent"
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            stroke={tone.stroke}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            fill="transparent"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.9, ease: "easeOut" }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-bold tracking-tight text-white">
            {clamped.toFixed(1)}%
          </span>
          <span className="text-xs text-slate-400 mt-0.5">{label}</span>
        </div>
      </div>
      <span className={`mt-2 text-xs font-medium ${tone.text}`}>{tone.badge}</span>
    </div>
  );
}
