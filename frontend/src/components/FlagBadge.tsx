"use client";

import React from "react";

export function IsraelFlag({ className = "w-5 h-3.5" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 32 22"
      className={`${className} rounded-[2px] shadow-sm ring-1 ring-slate-200 shrink-0`}
      aria-label="Israel Flag"
    >
      <rect width="32" height="22" fill="#FFFFFF" />
      <rect y="2.5" width="32" height="3" fill="#0038B8" />
      <rect y="16.5" width="32" height="3" fill="#0038B8" />
      <polygon
        points="16,6.8 19.6,13.1 12.4,13.1"
        fill="none"
        stroke="#0038B8"
        strokeWidth="1.2"
      />
      <polygon
        points="16,15.2 19.6,8.9 12.4,8.9"
        fill="none"
        stroke="#0038B8"
        strokeWidth="1.2"
      />
    </svg>
  );
}

export function PalestineFlag({ className = "w-5 h-3.5" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 32 22"
      className={`${className} rounded-[2px] shadow-sm ring-1 ring-slate-200 shrink-0`}
      aria-label="Palestine Flag"
    >
      <rect width="32" height="7.33" y="0" fill="#111827" />
      <rect width="32" height="7.33" y="7.33" fill="#FFFFFF" />
      <rect width="32" height="7.34" y="14.66" fill="#007A3D" />
      <polygon points="0,0 12.5,11 0,22" fill="#CE1126" />
    </svg>
  );
}

export function JerusalemPin({ className = "w-4 h-4" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" className={`${className} shrink-0`} fill="none">
      <path
        d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z"
        fill="#4F46E5"
      />
      <circle cx="12" cy="9" r="2.6" fill="#FFFFFF" />
    </svg>
  );
}

export function OriginBadge({ origin }: { origin: string }) {
  if (origin === "east_jerusalem") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-700 ring-1 ring-indigo-200/70">
        <JerusalemPin className="w-3.5 h-3.5" />
        East Jerusalem
      </span>
    );
  }
  if (origin === "palestine") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700 ring-1 ring-emerald-200/70">
        <PalestineFlag className="w-4 h-3" />
        Palestine
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-sky-50 px-2.5 py-1 text-xs font-medium text-sky-700 ring-1 ring-sky-200/70">
      <IsraelFlag className="w-4 h-3" />
      Israel
    </span>
  );
}
