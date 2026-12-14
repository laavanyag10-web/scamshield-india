export type VerdictType = 'safe' | 'suspicious' | 'likely_scam';
export type ConfidenceType = 'low' | 'medium' | 'high';
export type SeverityType = 'low' | 'medium' | 'high' | 'critical' | 'positive';

export interface ReasonItem {
  id: string;
  category: string;
  title: string;
  explanation: string;
  severity: SeverityType;
}

export interface HighlightSpan {
  start: number;
  end: number;
  rule_id: string;
  title: string;
  explanation: string;
  severity: SeverityType;
}

export interface LinkAnalysisResult {
  display_url: string;
  registrable_domain: string;
  signals: string[];
  reputation: 'clean' | 'flagged' | 'unavailable';
  reputation_source: string | null;
  domain_age_days: number | null;
  domain_age_status: 'known' | 'unknown' | 'unavailable';
  lookalike_of: string | null;
  is_official_brand_domain: boolean;
}

export interface CheckResponse {
  verdict: VerdictType;
  verdict_label: string;
  score: number;
  confidence: ConfidenceType;
  reasons: ReasonItem[];
  highlights: HighlightSpan[];
  links: LinkAnalysisResult[];
  advice: string[];
  skipped_checks: string[];
  ml_probability: number | null;
  disclaimer: string;
}

export interface FeedbackRequest {
  verdict_was_correct: boolean;
  user_label: 'scam' | 'legit' | 'unsure';
  predicted_verdict: VerdictType;
  consent_to_store_redacted: boolean;
  redacted_text?: string;
}

export interface StatsResponse {
  total_checks: number;
  verdict_distribution: Record<string, number>;
  top_categories: Record<string, number>;
}
