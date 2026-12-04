"use client";

import React, { useState } from "react";
import { Header } from "@/components/Header";
import { ScannerPanel } from "@/components/ScannerPanel";
import { InvestigationReportCard } from "@/components/InvestigationReportCard";
import { DisclaimerBanner } from "@/components/DisclaimerBanner";
import {
  investigateLink,
  investigateMessage,
  investigateScreenshot,
} from "@/lib/api";
import type { InvestigationReport, ScannerMode } from "@/types/investigation";

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [activeMode, setActiveMode] = useState<ScannerMode | null>(null);
  const [report, setReport] = useState<InvestigationReport | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  const runInvestigation = async (
    mode: ScannerMode,
    task: () => Promise<InvestigationReport>
  ) => {
    setIsLoading(true);
    setActiveMode(mode);
    setApiError(null);
    setReport(null);
    try {
      const result = await task();
      setReport(result);
    } catch (err) {
      setApiError(
        err instanceof Error
          ? err.message
          : "Unable to complete investigation. Check that the FastAPI backend is running."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col bg-slate-950 text-slate-100">
      <Header />

      <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col gap-6 px-4 py-8 sm:px-6 sm:py-10">
        {/* Hero Section */}
        <section className="space-y-3">
          <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
            Pakistan Cybersecurity Investigation Agent
          </div>
          <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
            Investigate suspicious messages, links, and screenshots before you
            act.
          </h1>
          <p className="max-w-2xl text-sm leading-relaxed text-slate-400 sm:text-base">
            ScamField PK uses tool-assisted AI investigation to extract
            entities, inspect Pakistan scam patterns across English, Urdu, and
            Roman Urdu, and report clear evidence.
          </p>
        </section>

        {/* Main Scanner */}
        <ScannerPanel
          isLoading={isLoading}
          onInvestigateMessage={(text) =>
            void runInvestigation("message", () => investigateMessage(text))
          }
          onInvestigateLink={(url) =>
            void runInvestigation("link", () => investigateLink(url))
          }
          onInvestigateScreenshot={(file) =>
            void runInvestigation("screenshot", () =>
              investigateScreenshot(file)
            )
          }
        />

        {/* Loading State */}
        {isLoading && (
          <section
            aria-live="polite"
            className="rounded-2xl border border-emerald-500/30 bg-emerald-500/5 p-5 text-sm text-emerald-100"
          >
            <div className="flex items-center gap-3">
              <div className="h-5 w-5 animate-spin rounded-full border-2 border-emerald-400 border-t-transparent" />
              <div>
                <p className="font-semibold text-emerald-300">
                  AI Agent Investigating ({activeMode?.toUpperCase()})...
                </p>
                <p className="text-xs text-slate-300">
                  Running inspection tools, checking warning signals, and
                  preparing structured evidence.
                </p>
              </div>
            </div>
          </section>
        )}

        {/* API Error Banner */}
        {apiError && !isLoading && (
          <section
            role="alert"
            className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-5 text-sm text-rose-200"
          >
            <div className="flex items-start justify-between gap-4">
              <div className="space-y-1">
                <p className="font-semibold text-rose-300">
                  Investigation Error
                </p>
                <p>{apiError}</p>
              </div>
              <button
                type="button"
                onClick={() => setApiError(null)}
                className="rounded-lg border border-rose-500/30 px-2.5 py-1 text-xs text-rose-200 hover:bg-rose-500/20"
              >
                Dismiss
              </button>
            </div>
          </section>
        )}

        {/* Structured Investigation Report */}
        {report && !isLoading && (
          <InvestigationReportCard
            report={report}
            onReset={() => setReport(null)}
          />
        )}

        {/* Capability Overview (shown when idle before first report) */}
        {!report && !isLoading && (
          <section
            aria-label="Investigation capabilities"
            className="grid grid-cols-1 gap-4 sm:grid-cols-3"
          >
            <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-4">
              <h2 className="text-sm font-semibold text-white">
                1. Message Analysis
              </h2>
              <p className="mt-1 text-xs leading-relaxed text-slate-400">
                Detects BISP/Ehsaas grant lures, JazzCash/Easypaisa OTP traps,
                fake overseas job fees, and urgent impersonation in English,
                Urdu, and Roman Urdu.
              </p>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-4">
              <h2 className="text-sm font-semibold text-white">
                2. Safe Link Inspection
              </h2>
              <p className="mt-1 text-xs leading-relaxed text-slate-400">
                Checks URL structure, passive DNS, lookalike domains, and Safe
                Browsing signals without ever opening or visiting the page.
              </p>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-4">
              <h2 className="text-sm font-semibold text-white">
                3. Screenshot Evidence
              </h2>
              <p className="mt-1 text-xs leading-relaxed text-slate-400">
                Uses Gemini multimodal vision to extract visible text, phone
                numbers, and links, then runs investigation tools on them.
              </p>
            </div>
          </section>
        )}

        <DisclaimerBanner />
      </main>
    </div>
  );
}
