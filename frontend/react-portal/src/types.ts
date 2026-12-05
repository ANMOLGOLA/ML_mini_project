export type TabKey = 'landing' | 'terminal' | 'ledger' | 'standards' | 'architecture';

export interface SyntheticSample {
  cheque_id: string;
  variant: string;
  layout: string;
  split: string;
  is_tampered: boolean;
}

export interface CropField {
  text: string;
  confidence: number;
}

export interface AmountCheckResult {
  status: 'MATCH' | 'MISMATCH' | 'UNABLE_TO_DETERMINE';
  numeric_normalized?: number;
  words_normalized?: number;
  difference?: number;
  reason: string;
}

export interface SignatureCheckResult {
  status: 'PASS' | 'SUSPICIOUS_DIVERGENCE' | 'UNABLE_TO_DETERMINE' | 'NO_REFERENCE_PROVIDED';
  similarity_score: number;
  baseline_score: number;
  siamese_score?: number;
  threshold: number;
  reason: string;
}

export interface ForensicsCheckResult {
  anomaly_score: number;
  summary: string;
  metrics: {
    ela_mean_error: number;
    ela_max_variance: number;
    noise_inconsistency: number;
    copy_move_matches: number;
  };
  flagged_regions: Array<{
    region: string;
    anomaly_type: string;
    severity: string;
    detail: string;
  }>;
}

export interface RiskAssessment {
  risk_score: number;
  risk_level: string;
  reasons: string[];
  missing_checks: string[];
  recommendation: string;
  breakdown: Record<string, number>;
}

export interface AuditResponse {
  status: string;
  check_id?: string;
  record_id: number;
  cheque_id: string;
  layout_used: string;
  preprocessing: {
    validation: {
      is_valid: boolean;
      width: number;
      height: number;
      aspect_ratio: number;
    };
    skew_angle: number;
    applied_steps: string[];
  };
  fields: {
    payee: CropField;
    amount_numbers: CropField;
    amount_words: CropField;
    date: CropField;
  };
  triad_checks: {
    amount_check: AmountCheckResult;
    signature_check: SignatureCheckResult;
    forensics_check: ForensicsCheckResult;
  };
  risk_assessment: RiskAssessment;
  visual_assets: {
    original_cheque: string;
    heatmap_overlay: string;
    crops: {
      payee?: string;
      amount_numbers?: string;
      amount_words?: string;
      signature?: string;
    };
  };
  pdf_download_url: string;
}

export interface LedgerItem {
  id: number;
  timestamp: string;
  cheque_id: string;
  bank?: string;
  payee?: string;
  amount?: number;
  status: string;
  risk_score?: number;
  report_path?: string;
  layout_used?: string;
  amount_status?: string;
  signature_status?: string;
  signature_score?: number;
  forensic_anomaly_score?: number;
  risk_level?: string;
  missing_checks_count?: number;
  reasons_summary?: string;
  officer_decision?: string;
  officer_name?: string;
}

export interface BankAccountProfile {
  account_id: string;
  holder_name: string;
  bank_code: string;
  branch_name: string;
  ifsc_code: string;
  account_type: string;
  account_status: string;
  specimen_preview?: string;
  ref_count?: number;
  has_signature?: boolean;
  embedding_sha256?: string;
  created_at?: string;
  last_enrolled_at?: string;
}

export type LedgerRecord = LedgerItem;
