export type ScannerMode = "message" | "link" | "screenshot";

export type RiskLevel =
  | "High Risk"
  | "Suspicious"
  | "Low Risk"
  | "Unverified";

export type EvidenceSeverity = "high" | "medium" | "low" | "info";

export interface EvidenceItem {
  source: string;
  finding: string;
  severity?: EvidenceSeverity;
}

export interface InvestigationReport {
  investigation_id?: string;
  input_type: ScannerMode;
  risk_level: RiskLevel;
  /** AI assessment score (0-100), not a verified probability */
  risk_score: number;
  summary: string;
  red_flags: string[];
  evidence: EvidenceItem[];
  tools_used?: string[];
  explanation: string;
  recommended_steps: string[];
  uncertainty_notes?: string;
  disclaimer: string;
  created_at?: string;
}
