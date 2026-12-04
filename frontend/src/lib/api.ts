import type { InvestigationReport } from "@/types/investigation";

const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export interface BackendHealth {
  status: string;
  service: string;
  version: string;
  gemini_configured: boolean;
  safe_browsing_configured: boolean;
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as { detail?: unknown };
    if (typeof data.detail === "string") {
      return data.detail;
    }
    if (Array.isArray(data.detail) && data.detail.length > 0) {
      const first = data.detail[0] as { msg?: string };
      if (first?.msg) return first.msg;
    }
  } catch {
    // Fall back to HTTP status text when body is not JSON
  }
  return `Request failed with status ${response.status}.`;
}

export async function getBackendHealth(): Promise<BackendHealth> {
  const response = await fetch(`${API_BASE_URL}/health`, {
    method: "GET",
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response));
  }
  return (await response.json()) as BackendHealth;
}

export async function investigateMessage(
  text: string
): Promise<InvestigationReport> {
  const response = await fetch(`${API_BASE_URL}/api/investigate/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response));
  }
  return (await response.json()) as InvestigationReport;
}

export async function investigateLink(
  url: string
): Promise<InvestigationReport> {
  const response = await fetch(`${API_BASE_URL}/api/investigate/link`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response));
  }
  return (await response.json()) as InvestigationReport;
}

export async function investigateScreenshot(
  file: File
): Promise<InvestigationReport> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/investigate/screenshot`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response));
  }
  return (await response.json()) as InvestigationReport;
}
