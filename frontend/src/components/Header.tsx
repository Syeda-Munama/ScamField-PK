"use client";

import React, { useEffect, useState } from "react";
import { getBackendHealth, type BackendHealth } from "@/lib/api";

export function Header() {
  const [health, setHealth] = useState<BackendHealth | null>(null);
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    let active = true;
    getBackendHealth()
      .then((data) => {
        if (active) {
          setHealth(data);
          setOffline(false);
        }
      })
      .catch(() => {
        if (active) {
          setHealth(null);
          setOffline(true);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  let dotColor = "bg-slate-400";
  let statusText = "Checking Agent API...";

  if (offline) {
    dotColor = "bg-rose-400";
    statusText = "Backend Offline";
  } else if (health) {
    if (health.gemini_configured) {
      dotColor = "bg-emerald-400";
      statusText = "AI Agent Ready";
    } else {
      dotColor = "bg-amber-400";
      statusText = "Gemini Key Missing";
    }
  }

  return (
    <header className="border-b border-slate-800/80 bg-slate-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4 sm:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-emerald-500/30 bg-emerald-500/10 text-emerald-400">
            <svg
              className="h-5 w-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
              <path d="m9 12 2 2 4-4" />
            </svg>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-lg font-bold tracking-tight text-white">
                ScamField <span className="text-emerald-400">PK</span>
              </span>
              <span className="hidden rounded-full border border-cyan-500/30 bg-cyan-500/10 px-2 py-0.5 text-[11px] font-medium text-cyan-300 sm:inline-block">
                DevFest Pakistan 2026
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Don&apos;t get scammed. Let AI investigate first.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 rounded-full border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs text-slate-300">
          <span className={`h-2 w-2 rounded-full ${dotColor}`} />
          <span>{statusText}</span>
        </div>
      </div>
    </header>
  );
}
