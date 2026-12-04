import React from "react";
import type {
  EvidenceSeverity,
  InvestigationReport,
  RiskLevel,
} from "@/types/investigation";

interface InvestigationReportCardProps {
  report: InvestigationReport;
  onReset: () => void;
}

const RISK_STYLES: Record<
  RiskLevel,
  { badge: string; bar: string; border: string; accent: string }
> = {
  "High Risk": {
    badge: "border-rose-500/40 bg-rose-500/15 text-rose-300",
    bar: "bg-rose-500",
    border: "border-rose-500/30",
    accent: "text-rose-400",
  },
  Suspicious: {
    badge: "border-amber-500/40 bg-amber-500/15 text-amber-300",
    bar: "bg-amber-500",
    border: "border-amber-500/30",
    accent: "text-amber-400",
  },
  "Low Risk": {
    badge: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
    bar: "bg-emerald-500",
    border: "border-emerald-500/30",
    accent: "text-emerald-400",
  },
  Unverified: {
    badge: "border-slate-500/40 bg-slate-500/15 text-slate-300",
    bar: "bg-slate-400",
    border: "border-slate-700",
    accent: "text-slate-300",
  },
};

const SEVERITY_BADGE: Record<EvidenceSeverity, string> = {
  high: "border-rose-500/40 bg-rose-500/10 text-rose-300",
  medium: "border-amber-500/40 bg-amber-500/10 text-amber-300",
  low: "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
  info: "border-cyan-500/40 bg-cyan-500/10 text-cyan-300",
};

export function InvestigationReportCard({
  report,
  onReset,
}: InvestigationReportCardProps) {
  const style = RISK_STYLES[report.risk_level] ?? RISK_STYLES.Unverified;
  const clampedScore = Math.max(0, Math.min(100, report.risk_score));

  return (
    <article
      aria-label="Investigation report"
      className={`rounded-2xl border ${style.border} bg-slate-900/90 p-5 shadow-xl shadow-black/40 sm:p-6`}
    >
      {/* Top Risk Header */}
      <div className="flex flex-col gap-4 border-b border-slate-800 pb-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`inline-flex items-center rounded-full border px-3 py-1 text-xs font-semibold ${style.badge}`}
            >
              {report.risk_level}
            </span>
            <span className="rounded-full border border-slate-700 bg-slate-800/80 px-2.5 py-0.5 text-xs uppercase tracking-wide text-slate-300">
              {report.input_type} scan
            </span>
          </div>
          <h2 className="text-lg font-bold text-white sm:text-xl">
            Investigation Report
          </h2>
        </div>

        <div className="min-w-[190px] rounded-xl border border-slate-800 bg-slate-950/80 p-3">
          <div className="flex items-baseline justify-between gap-3">
            <span className="text-xs font-medium text-slate-400">
              AI Risk Score
            </span>
            <span className={`text-xl font-bold tabular-nums ${style.accent}`}>
              {clampedScore}
              <span className="text-xs font-normal text-slate-500">/100</span>
            </span>
          </div>
          <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className={`h-full rounded-full transition-all duration-300 ${style.bar}`}
              style={{ width: `${clampedScore}%` }}
            />
          </div>
          <p className="mt-1.5 text-[11px] text-slate-400">
            AI assessment score — not a verified probability
          </p>
        </div>
      </div>

      {/* Tools Used Trace */}
      {report.tools_used && report.tools_used.length > 0 && (
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <span className="text-xs font-medium text-slate-400">
            Agent tools executed:
          </span>
          {report.tools_used.map((tool) => (
            <span
              key={tool}
              className="rounded-md border border-cyan-500/30 bg-cyan-500/10 px-2 py-0.5 font-mono text-[11px] text-cyan-300"
            >
              {tool}
            </span>
          ))}
        </div>
      )}

      {/* Summary */}
      <div className="mt-5 space-y-1.5">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          Summary
        </h3>
        <p className="text-sm leading-relaxed text-slate-100">
          {report.summary}
        </p>
      </div>

      {/* Red Flags & Recommended Steps */}
      <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
          <h3 className="text-sm font-semibold text-white">
            Identified Red Flags ({report.red_flags.length})
          </h3>
          {report.red_flags.length === 0 ? (
            <p className="mt-2 text-xs text-slate-400">
              No clear scam red flags were detected in the submitted input.
            </p>
          ) : (
            <ul className="mt-2.5 space-y-2 text-xs leading-relaxed text-slate-300">
              {report.red_flags.map((flag, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-rose-400" />
                  <span>{flag}</span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-xl border border-slate-800 bg-slate-950/70 p-4">
          <h3 className="text-sm font-semibold text-white">
            Recommended Next Steps
          </h3>
          <ul className="mt-2.5 space-y-2 text-xs leading-relaxed text-slate-300">
            {report.recommended_steps.map((step, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="mt-0.5 font-mono text-[11px] font-bold text-emerald-400">
                  {idx + 1}.
                </span>
                <span>{step}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>

      {/* Evidence Gathered */}
      <section className="mt-4 rounded-xl border border-slate-800 bg-slate-950/70 p-4">
        <h3 className="text-sm font-semibold text-white">
          Evidence Gathered &amp; Sources ({report.evidence.length})
        </h3>
        {report.evidence.length === 0 ? (
          <p className="mt-2 text-xs text-slate-400">
            No structured tool evidence items were attached.
          </p>
        ) : (
          <div className="mt-3 space-y-2.5">
            {report.evidence.map((item, idx) => {
              const sev = item.severity ?? "info";
              return (
                <div
                  key={idx}
                  className="rounded-lg border border-slate-800/90 bg-slate-900/70 p-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-mono text-xs font-medium text-cyan-300">
                      {item.source}
                    </span>
                    <span
                      className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase ${
                        SEVERITY_BADGE[sev] ?? SEVERITY_BADGE.info
                      }`}
                    >
                      {sev}
                    </span>
                  </div>
                  <p className="mt-1.5 text-xs leading-relaxed text-slate-300">
                    {item.finding}
                  </p>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* Detailed Explanation */}
      <section className="mt-4 rounded-xl border border-slate-800 bg-slate-950/70 p-4">
        <h3 className="text-sm font-semibold text-white">
          Why This May Be Risky or Unverified
        </h3>
        <p className="mt-2 text-xs leading-relaxed text-slate-300 sm:text-sm">
          {report.explanation}
        </p>

        {report.uncertainty_notes && (
          <div className="mt-3 rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-200">
            <strong className="font-semibold">Uncertainty note: </strong>
            {report.uncertainty_notes}
          </div>
        )}
      </section>

      {/* Footer / Disclaimer / New Investigation */}
      <div className="mt-5 flex flex-col gap-3 border-t border-slate-800 pt-4 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-[11px] text-slate-400">{report.disclaimer}</p>
        <button
          type="button"
          onClick={onReset}
          className="shrink-0 rounded-xl border border-slate-700 bg-slate-800 px-4 py-2 text-xs font-semibold text-slate-200 transition hover:border-emerald-500/50 hover:text-white"
        >
          Clear Report
        </button>
      </div>
    </article>
  );
}
