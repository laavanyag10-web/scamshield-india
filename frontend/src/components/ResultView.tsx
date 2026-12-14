import { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Copy,
  Info,
  Link2Off,
  PhoneCall,
  ShieldAlert,
  ShieldCheck,
  ThumbsDown,
  ThumbsUp,
} from 'lucide-react';
import { submitFeedback } from '../api/client';
import type { TranslationDict } from '../i18n/translations';
import type { CheckResponse } from '../types/api';
import { HighlightedMessage } from './HighlightedMessage';

interface ResultViewProps {
  originalText: string;
  result: CheckResponse;
  t: TranslationDict;
}

export function ResultView({ originalText, result, t }: ResultViewProps) {
  const [feedbackChoice, setFeedbackChoice] = useState<boolean | null>(null);
  const [userLabel, setUserLabel] = useState<'scam' | 'legit' | 'unsure'>('scam');
  const [consentRedacted, setConsentRedacted] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState(false);
  const [feedbackError, setFeedbackError] = useState<string | null>(null);
  const [copiedWarning, setCopiedWarning] = useState(false);

  const bannerConfig = {
    safe: {
      bg: 'bg-emerald-50 border-emerald-400 text-emerald-950 dark:bg-emerald-950/50 dark:border-emerald-600 dark:text-emerald-100',
      meter: 'bg-emerald-600',
      icon: <ShieldCheck className="h-8 w-8 shrink-0 text-emerald-700 dark:text-emerald-300" aria-hidden="true" />,
      title: t.verdictSafe,
    },
    suspicious: {
      bg: 'bg-amber-50 border-amber-400 text-amber-950 dark:bg-amber-950/50 dark:border-amber-600 dark:text-amber-100',
      meter: 'bg-amber-500',
      icon: <AlertTriangle className="h-8 w-8 shrink-0 text-amber-700 dark:text-amber-300" aria-hidden="true" />,
      title: t.verdictSuspicious,
    },
    likely_scam: {
      bg: 'bg-red-50 border-red-400 text-red-950 dark:bg-red-950/50 dark:border-red-600 dark:text-red-100',
      meter: 'bg-red-600',
      icon: <ShieldAlert className="h-8 w-8 shrink-0 text-red-700 dark:text-red-300" aria-hidden="true" />,
      title: t.verdictLikelyScam,
    },
  }[result.verdict];

  async function handleSendFeedback() {
    if (feedbackChoice === null) return;
    setFeedbackError(null);
    try {
      await submitFeedback({
        verdict_was_correct: feedbackChoice,
        user_label: userLabel,
        predicted_verdict: result.verdict,
        consent_to_store_redacted: consentRedacted,
        redacted_text: consentRedacted ? originalText : undefined,
      });
      setFeedbackSent(true);
    } catch {
      setFeedbackError(t.genericError);
    }
  }

  async function handleShareWarning() {
    const topTitles = result.reasons
      .filter((r) => r.severity !== 'positive')
      .slice(0, 3)
      .map((r) => `• ${r.title}`)
      .join('\n');

    const warningText =
      `⚠️ Scam Awareness Alert (ScamShield India)\n` +
      `Be careful with messages showing these red flags:\n` +
      `${topTitles || '• Urgent demands for OTP, PIN, KYC update, or unknown links'}\n\n` +
      `Never click unknown links, never share OTP/UPI PIN, and never scan QR codes to receive money.\n` +
      `If scammed in India, call 1930 or report at cybercrime.gov.in immediately.`;

    try {
      await navigator.clipboard.writeText(warningText);
      setCopiedWarning(true);
      setTimeout(() => setCopiedWarning(false), 3000);
    } catch {
      // Clipboard fallback ignored cleanly in non-HTTPS test environments
    }
  }

  return (
    <section className="space-y-6" aria-live="polite" data-testid="result-view">
      {/* Verdict Banner: colour + icon + text */}
      <div className={`rounded-2xl border-2 p-5 sm:p-6 ${bannerConfig.bg}`}>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-3">
            {bannerConfig.icon}
            <div>
              <h2 className="text-2xl font-bold tracking-tight" data-testid="verdict-heading">
                {bannerConfig.title}
              </h2>
              <p className="mt-1 text-sm opacity-90">
                {t.confidenceLabel}:{' '}
                <span className="font-semibold">{t.confidenceLevels[result.confidence]}</span>
              </p>
            </div>
          </div>

          <div className="min-w-[170px]">
            <div className="flex items-baseline justify-between text-sm font-semibold">
              <span>{t.riskScoreLabel}</span>
              <span>{result.score} / 100</span>
            </div>
            <div
              className="mt-1.5 h-3 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800"
              role="progressbar"
              aria-valuenow={result.score}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label={t.riskScoreLabel}
            >
              <div
                className={`h-full transition-all duration-300 ${bannerConfig.meter}`}
                style={{ width: `${result.score}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Highlighted original text */}
      {result.highlights.length > 0 && (
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-lg font-bold">{t.highlightedSectionTitle}</h3>
          <p className="mb-3 mt-1 text-sm text-slate-600 dark:text-slate-400">
            {t.highlightedHint}
          </p>
          <HighlightedMessage text={originalText} highlights={result.highlights} />
        </div>
      )}

      {/* Plain-language reasons */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-lg font-bold">{t.reasonsTitle}</h3>
        <ul className="mt-3 space-y-3">
          {result.reasons.map((reason) => (
            <li
              key={reason.id}
              className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 dark:border-slate-800 dark:bg-slate-950/60"
            >
              <div className="flex items-start gap-2.5">
                {reason.severity === 'positive' ? (
                  <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                ) : (
                  <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600 dark:text-amber-400" aria-hidden="true" />
                )}
                <div>
                  <p className="font-semibold text-slate-900 dark:text-slate-100">{reason.title}</p>
                  <p className="mt-0.5 text-sm text-slate-700 dark:text-slate-300">
                    {reason.explanation}
                  </p>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>

      {/* Extracted links (always defanged, never clickable) */}
      {result.links.length > 0 && (
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center gap-2">
            <Link2Off className="h-5 w-5 text-slate-700 dark:text-slate-300" aria-hidden="true" />
            <h3 className="text-lg font-bold">{t.linksTitle}</h3>
          </div>
          <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">{t.linksNote}</p>

          <div className="mt-3 space-y-3">
            {result.links.map((link) => (
              <div
                key={link.display_url}
                className="rounded-xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-950/60"
              >
                <p className="break-all font-mono text-sm font-semibold text-slate-900 dark:text-slate-100">
                  {link.display_url}
                </p>

                <div className="mt-2 flex flex-wrap gap-2 text-xs">
                  <span className="rounded-full bg-slate-200 px-2.5 py-1 font-medium text-slate-800 dark:bg-slate-800 dark:text-slate-200">
                    {t.reputationLabel}: {t.reputationStatus[link.reputation]}
                  </span>
                  <span className="rounded-full bg-slate-200 px-2.5 py-1 font-medium text-slate-800 dark:bg-slate-800 dark:text-slate-200">
                    {t.domainAgeLabel}:{' '}
                    {link.domain_age_status === 'known' && link.domain_age_days !== null
                      ? `${link.domain_age_days} ${t.domainAgeDays}`
                      : t.domainAgeUnknown}
                  </span>
                  {link.lookalike_of && (
                    <span className="rounded-full bg-red-200 px-2.5 py-1 font-semibold text-red-900 dark:bg-red-900/70 dark:text-red-100">
                      {t.lookalikeLabel}: {link.lookalike_of}
                    </span>
                  )}
                  {link.is_official_brand_domain && (
                    <span className="rounded-full bg-emerald-200 px-2.5 py-1 font-semibold text-emerald-900 dark:bg-emerald-900/70 dark:text-emerald-100">
                      {t.officialDomainBadge}
                    </span>
                  )}
                </div>

                {link.signals.length > 0 && (
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700 dark:text-slate-300">
                    {link.signals.map((sig) => (
                      <li key={sig}>{sig}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Skipped checks notice */}
      {result.skipped_checks.length > 0 && (
        <div className="rounded-xl border border-slate-200 bg-slate-100 p-4 text-sm text-slate-700 dark:border-slate-800 dark:bg-slate-900/70 dark:text-slate-300">
          <div className="flex items-center gap-2 font-semibold">
            <Info className="h-4 w-4 shrink-0" aria-hidden="true" />
            <span>{t.skippedTitle}</span>
          </div>
          <ul className="mt-1 list-disc pl-6">
            {result.skipped_checks.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      {/* What to do now + India helpline box */}
      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h3 className="text-lg font-bold">{t.adviceTitle}</h3>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-sm leading-relaxed text-slate-800 dark:text-slate-200">
            {result.advice.map((tip) => (
              <li key={tip}>{tip}</li>
            ))}
          </ul>
          <button
            type="button"
            onClick={handleShareWarning}
            className="mt-4 inline-flex items-center gap-2 rounded-xl border border-indigo-300 bg-indigo-50 px-4 py-2 text-sm font-semibold text-indigo-900 transition hover:bg-indigo-100 focus:outline-none focus:ring-2 focus:ring-indigo-500 dark:border-indigo-700 dark:bg-indigo-950 dark:text-indigo-100 dark:hover:bg-indigo-900"
          >
            <Copy className="h-4 w-4" aria-hidden="true" />
            {copiedWarning ? t.shareWarningCopied : t.shareWarningBtn}
          </button>
        </div>

        <div className="rounded-2xl border border-blue-200 bg-blue-50 p-5 text-blue-950 shadow-sm dark:border-blue-900 dark:bg-blue-950/40 dark:text-blue-100">
          <div className="flex items-center gap-2">
            <PhoneCall className="h-5 w-5 shrink-0" aria-hidden="true" />
            <h3 className="text-lg font-bold">{t.indiaHelplineBoxTitle}</h3>
          </div>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-sm leading-relaxed">
            {t.indiaHelplineSteps.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ul>
        </div>
      </div>

      {/* Opt-in feedback */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h3 className="text-base font-bold">{t.feedbackTitle}</h3>
        {feedbackSent ? (
          <p className="mt-2 text-sm font-medium text-emerald-700 dark:text-emerald-300" data-testid="feedback-thanks">
            {t.feedbackThanks}
          </p>
        ) : (
          <div className="mt-3 space-y-3">
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => setFeedbackChoice(true)}
                aria-pressed={feedbackChoice === true}
                className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-sm font-medium transition ${
                  feedbackChoice === true
                    ? 'border-emerald-600 bg-emerald-50 text-emerald-900 dark:bg-emerald-950 dark:text-emerald-100'
                    : 'border-slate-300 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800'
                }`}
              >
                <ThumbsUp className="h-4 w-4" aria-hidden="true" />
                {t.feedbackCorrectYes}
              </button>
              <button
                type="button"
                onClick={() => setFeedbackChoice(false)}
                aria-pressed={feedbackChoice === false}
                className={`inline-flex items-center gap-2 rounded-xl border px-3.5 py-2 text-sm font-medium transition ${
                  feedbackChoice === false
                    ? 'border-red-600 bg-red-50 text-red-900 dark:bg-red-950 dark:text-red-100'
                    : 'border-slate-300 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800'
                }`}
              >
                <ThumbsDown className="h-4 w-4" aria-hidden="true" />
                {t.feedbackCorrectNo}
              </button>
            </div>

            {feedbackChoice !== null && (
              <div className="space-y-3 pt-1">
                <div className="flex flex-wrap items-center gap-3 text-sm">
                  <span className="font-medium">{t.feedbackLabelPrompt}</span>
                  {(['scam', 'legit', 'unsure'] as const).map((lbl) => (
                    <label key={lbl} className="inline-flex items-center gap-1.5 cursor-pointer">
                      <input
                        type="radio"
                        name="user_label"
                        value={lbl}
                        checked={userLabel === lbl}
                        onChange={() => setUserLabel(lbl)}
                      />
                      <span>
                        {lbl === 'scam'
                          ? t.feedbackLabelScam
                          : lbl === 'legit'
                            ? t.feedbackLabelLegit
                            : t.feedbackLabelUnsure}
                      </span>
                    </label>
                  ))}
                </div>

                <label className="flex items-start gap-2 text-sm text-slate-700 dark:text-slate-300 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={consentRedacted}
                    onChange={(e) => setConsentRedacted(e.target.checked)}
                    className="mt-1"
                  />
                  <span>{t.feedbackConsentLabel}</span>
                </label>

                {feedbackError && (
                  <p className="text-sm text-red-600 dark:text-red-400">{feedbackError}</p>
                )}

                <button
                  type="button"
                  onClick={handleSendFeedback}
                  className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-slate-200"
                >
                  {t.feedbackSubmit}
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </section>
  );
}
