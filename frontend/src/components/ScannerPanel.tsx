"use client";

import React, { useEffect, useState } from "react";
import type { ScannerMode } from "@/types/investigation";

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024; // 5 MB
const ACCEPTED_IMAGE_TYPES = ["image/png", "image/jpeg", "image/webp"];

const SAMPLE_MESSAGES: { label: string; text: string }[] = [
  {
    label: "BISP / Cash Grant SMS",
    text: "Mubarak ho! Apka Benazir Income Support Rs. 25,000 manzoor ho gaya hai. Raqam wasool karne ke liye abhi apna CNIC aur JazzCash OTP 0300-1234567 par bhejen warna aaj raat block ho jayega.",
  },
  {
    label: "Fake Overseas Job Offer",
    text: "Urgent Hiring for Dubai Security & Data Entry! Salary 4500 AED + Free Visa. Send Rs. 15,000 processing fee via Easypaisa today to confirm your seat. Limited slots!",
  },
  {
    label: "Bank Account Suspension",
    text: "Dear Customer, your HBL account has been temporarily restricted due to incomplete biometric verification. Click http://hbl-verify-pk-secure.xyz/login and enter your ATM PIN immediately.",
  },
];

const SAMPLE_LINKS: { label: string; url: string }[] = [
  {
    label: "Suspicious Bank Lookalike",
    url: "http://hbl-verify-pk-secure.xyz/login",
  },
  {
    label: "Unknown Portal",
    url: "https://random-grant-portal-2026.example/apply",
  },
  {
    label: "Official BISP Domain",
    url: "https://www.bisp.gov.pk",
  },
];

interface ScannerPanelProps {
  isLoading: boolean;
  onInvestigateMessage: (text: string) => void;
  onInvestigateLink: (url: string) => void;
  onInvestigateScreenshot: (file: File) => void;
}

export function ScannerPanel({
  isLoading,
  onInvestigateMessage,
  onInvestigateLink,
  onInvestigateScreenshot,
}: ScannerPanelProps) {
  const [mode, setMode] = useState<ScannerMode>("message");
  const [messageText, setMessageText] = useState("");
  const [urlInput, setUrlInput] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  const handleModeChange = (nextMode: ScannerMode) => {
    if (isLoading) return;
    setMode(nextMode);
    setError(null);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setError(null);
    const file = e.target.files?.[0] ?? null;
    if (!file) {
      setSelectedFile(null);
      setPreviewUrl(null);
      return;
    }
    if (!ACCEPTED_IMAGE_TYPES.includes(file.type)) {
      setSelectedFile(null);
      setPreviewUrl(null);
      setError("Unsupported file type. Please upload a PNG, JPG, or WEBP image.");
      return;
    }
    if (file.size > MAX_FILE_SIZE_BYTES) {
      setSelectedFile(null);
      setPreviewUrl(null);
      setError("File is too large. Maximum allowed screenshot size is 5 MB.");
      return;
    }
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleAnalyze = (e: React.FormEvent) => {
    e.preventDefault();
    if (isLoading) return;
    setError(null);

    if (mode === "message") {
      const trimmed = messageText.trim();
      if (trimmed.length < 5) {
        setError("Please paste at least 5 characters of the suspicious message.");
        return;
      }
      onInvestigateMessage(trimmed);
      return;
    }

    if (mode === "link") {
      const trimmed = urlInput.trim();
      if (!trimmed) {
        setError("Please enter a suspicious URL to inspect.");
        return;
      }
      try {
        const parsed = new URL(trimmed);
        if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
          setError("Only http:// or https:// URLs are supported.");
          return;
        }
      } catch {
        setError(
          "Invalid URL format. Include http:// or https:// (e.g. https://example.com)."
        );
        return;
      }
      onInvestigateLink(trimmed);
      return;
    }

    if (!selectedFile) {
      setError("Please select a PNG, JPG, or WEBP screenshot first.");
      return;
    }
    onInvestigateScreenshot(selectedFile);
  };

  const tabs: { id: ScannerMode; label: string; subtitle: string }[] = [
    { id: "message", label: "Message", subtitle: "SMS, WhatsApp, Email, Jobs" },
    { id: "link", label: "Link", subtitle: "URL & Domain Check" },
    { id: "screenshot", label: "Screenshot", subtitle: "Image & Ad Analysis" },
  ];

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5 shadow-xl shadow-black/30 sm:p-6">
      {/* Scanner Mode Tabs */}
      <div
        role="tablist"
        aria-label="Investigation scanner modes"
        className="grid grid-cols-1 gap-2 sm:grid-cols-3"
      >
        {tabs.map((tab) => {
          const active = mode === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={active}
              disabled={isLoading}
              onClick={() => handleModeChange(tab.id)}
              className={`flex flex-col items-start rounded-xl border px-4 py-3 text-left transition ${
                active
                  ? "border-emerald-500/60 bg-emerald-500/10 text-white"
                  : "border-slate-800 bg-slate-950/60 text-slate-400 hover:border-slate-700 hover:text-slate-200"
              } disabled:cursor-not-allowed disabled:opacity-60`}
            >
              <span className="text-sm font-semibold">{tab.label}</span>
              <span className="text-xs text-slate-400">{tab.subtitle}</span>
            </button>
          );
        })}
      </div>

      <form onSubmit={handleAnalyze} className="mt-5 space-y-4">
        {mode === "message" && (
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <label
                htmlFor="message-input"
                className="text-sm font-medium text-slate-200"
              >
                Paste suspicious message (English, Urdu, or Roman Urdu)
              </label>
              <span className="text-xs text-slate-400">
                {messageText.length} / 5000 characters
              </span>
            </div>

            <textarea
              id="message-input"
              rows={6}
              maxLength={5000}
              value={messageText}
              onChange={(e) => {
                setMessageText(e.target.value);
                setError(null);
              }}
              placeholder="Paste an SMS, WhatsApp forward, job offer, or payment request here..."
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500"
            />

            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs text-slate-400">Try a sample:</span>
              {SAMPLE_MESSAGES.map((sample) => (
                <button
                  key={sample.label}
                  type="button"
                  disabled={isLoading}
                  onClick={() => {
                    setMessageText(sample.text);
                    setError(null);
                  }}
                  className="rounded-lg border border-slate-700 bg-slate-800/70 px-2.5 py-1 text-xs text-slate-300 transition hover:border-emerald-500/50 hover:text-white disabled:opacity-50"
                >
                  {sample.label}
                </button>
              ))}
            </div>
          </div>
        )}

        {mode === "link" && (
          <div className="space-y-3">
            <label
              htmlFor="url-input"
              className="block text-sm font-medium text-slate-200"
            >
              Enter suspicious website URL
            </label>
            <input
              id="url-input"
              type="url"
              value={urlInput}
              onChange={(e) => {
                setUrlInput(e.target.value);
                setError(null);
              }}
              placeholder="https://example-bank-verify.com/login"
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 font-mono text-sm text-slate-100 placeholder-slate-500 focus:border-emerald-500 focus:outline-none focus:ring-1 focus:ring-emerald-500"
            />
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs text-slate-400">Try a sample:</span>
              {SAMPLE_LINKS.map((sample) => (
                <button
                  key={sample.label}
                  type="button"
                  disabled={isLoading}
                  onClick={() => {
                    setUrlInput(sample.url);
                    setError(null);
                  }}
                  className="rounded-lg border border-slate-700 bg-slate-800/70 px-2.5 py-1 text-xs text-slate-300 transition hover:border-emerald-500/50 hover:text-white disabled:opacity-50"
                >
                  {sample.label}
                </button>
              ))}
            </div>
            <p className="text-xs text-slate-400">
              Safe inspection only: ScamField PK checks URL structure, passive
              DNS, and Safe Browsing signals without ever opening the link.
            </p>
          </div>
        )}

        {mode === "screenshot" && (
          <div className="space-y-3">
            <label
              htmlFor="screenshot-input"
              className="block text-sm font-medium text-slate-200"
            >
              Upload screenshot (PNG, JPG, WEBP — max 5 MB)
            </label>
            <label
              htmlFor="screenshot-input"
              className="flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-slate-700 bg-slate-950/70 px-4 py-6 text-center transition hover:border-emerald-500/60"
            >
              {previewUrl ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={previewUrl}
                  alt="Uploaded screenshot preview"
                  className="mb-3 max-h-48 rounded-lg border border-slate-800 object-contain"
                />
              ) : (
                <svg
                  className="mb-2 h-8 w-8 text-slate-400"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <rect width="18" height="18" x="3" y="3" rx="2" ry="2" />
                  <circle cx="9" cy="9" r="2" />
                  <path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21" />
                </svg>
              )}
              <span className="text-sm font-medium text-slate-200">
                {selectedFile
                  ? selectedFile.name
                  : "Click to choose a screenshot"}
              </span>
              <span className="mt-1 text-xs text-slate-400">
                {selectedFile
                  ? `${(selectedFile.size / 1024).toFixed(1)} KB • ${selectedFile.type} (click to replace)`
                  : "WhatsApp chats, payment requests, social ads, or fake job posters"}
              </span>
              <input
                id="screenshot-input"
                type="file"
                accept="image/png,image/jpeg,image/webp"
                onChange={handleFileChange}
                className="sr-only"
              />
            </label>
          </div>
        )}

        {error && (
          <div
            role="alert"
            className="rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-2.5 text-sm text-rose-300"
          >
            {error}
          </div>
        )}

        <div className="flex flex-col gap-3 pt-1 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-xs text-slate-400">
            AI investigates using tools &amp; gathers evidence before scoring.
          </p>
          <button
            type="submit"
            disabled={isLoading}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-500 px-6 py-3 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <svg
              className={`h-4 w-4 ${isLoading ? "animate-spin" : ""}`}
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.2"
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
            >
              {isLoading ? (
                <path d="M21 12a9 9 0 1 1-6.219-8.56" />
              ) : (
                <>
                  <circle cx="11" cy="11" r="8" />
                  <path d="m21 21-4.3-4.3" />
                </>
              )}
            </svg>
            {isLoading ? "Investigating..." : "Analyze Input"}
          </button>
        </div>
      </form>
    </div>
  );
}
