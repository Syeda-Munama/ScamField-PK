import React from "react";

export function DisclaimerBanner() {
  return (
    <section
      aria-label="Security and AI disclaimer"
      className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4 text-xs leading-relaxed text-slate-400 sm:p-5"
    >
      <div className="flex items-start gap-3">
        <svg
          className="mt-0.5 h-4 w-4 shrink-0 text-amber-400"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          aria-hidden="true"
        >
          <path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
          <line x1="12" y1="9" x2="12" y2="13" />
          <line x1="12" y1="17" x2="12.01" y2="17" />
        </svg>
        <div className="space-y-1">
          <p className="font-semibold text-slate-200">
            Decision-Support &amp; Privacy Notice
          </p>
          <p>
            ScamField PK provides AI-assisted investigation findings for decision
            support only — never a guarantee of safety. Suspicious URLs are
            inspected without opening or visiting them.{" "}
            <strong className="text-slate-200">
              Never share your passwords, OTPs, CNIC copies, or banking PINs
            </strong>{" "}
            here or with anyone contacting you.
          </p>
        </div>
      </div>
    </section>
  );
}
