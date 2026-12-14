import { useState, type FormEvent } from 'react';
import { Lock, Search, Sparkles } from 'lucide-react';
import { ApiError, checkMessage } from '../api/client';
import { ResultView } from '../components/ResultView';
import { EXAMPLE_MESSAGES } from '../data/examples';
import type { Language, TranslationDict } from '../i18n/translations';
import type { CheckResponse } from '../types/api';

interface HomePageProps {
  lang: Language;
  t: TranslationDict;
}

export function HomePage({ lang, t }: HomePageProps) {
  const [inputText, setInputText] = useState('');
  const [checkedText, setCheckedText] = useState('');
  const [result, setResult] = useState<CheckResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isRateLimited, setIsRateLimited] = useState(false);

  async function runCheck(textToCheck: string) {
    const trimmed = textToCheck.trim();
    if (!trimmed) {
      setErrorMsg(t.emptyError);
      setIsRateLimited(false);
      return;
    }

    setLoading(true);
    setErrorMsg(null);
    setIsRateLimited(false);
    try {
      const data = await checkMessage(trimmed);
      setCheckedText(trimmed);
      setResult(data);
    } catch (err) {
      if (err instanceof ApiError && err.status === 429) {
        setIsRateLimited(true);
        setErrorMsg(err.message);
      } else if (err instanceof ApiError) {
        setErrorMsg(err.message);
      } else {
        setErrorMsg(t.genericError);
      }
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    void runCheck(inputText);
  }

  function handleTryExample(exampleText: string) {
    setInputText(exampleText);
    void runCheck(exampleText);
  }

  function handleClear() {
    setInputText('');
    setCheckedText('');
    setResult(null);
    setErrorMsg(null);
    setIsRateLimited(false);
  }

  return (
    <div className="space-y-8">
      {/* Hero + Input Box */}
      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 sm:p-8">
        <h1 className="text-2xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-3xl">
          {t.heroTitle}
        </h1>
        <p className="mt-2 text-base leading-relaxed text-slate-700 dark:text-slate-300">
          {t.heroSubtitle}
        </p>

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label
              htmlFor="scam-input"
              className="block text-base font-semibold text-slate-900 dark:text-slate-100"
            >
              {t.inputLabel}
            </label>
            <textarea
              id="scam-input"
              rows={5}
              maxLength={5000}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={t.inputPlaceholder}
              className="mt-2 w-full rounded-xl border border-slate-300 bg-slate-50 p-4 text-base text-slate-900 placeholder:text-slate-500 focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100 dark:placeholder:text-slate-400"
            />
            <div className="mt-1 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
              <span className="inline-flex items-center gap-1.5">
                <Lock className="h-3.5 w-3.5" aria-hidden="true" />
                {t.privacyNote}
              </span>
              <span>{inputText.length} / 5000</span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-3 text-base font-bold text-white shadow-sm transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-60"
            >
              <Search className="h-5 w-5" aria-hidden="true" />
              {loading ? t.checkingButton : t.checkButton}
            </button>

            {(inputText || result) && (
              <button
                type="button"
                onClick={handleClear}
                className="rounded-xl border border-slate-300 px-4 py-3 text-base font-medium text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
              >
                {t.clearButton}
              </button>
            )}
          </div>
        </form>

        {/* Synthetic Example Buttons */}
        <div className="mt-6 border-t border-slate-200 pt-5 dark:border-slate-800">
          <div className="flex items-center gap-1.5 text-sm font-semibold text-slate-700 dark:text-slate-300">
            <Sparkles className="h-4 w-4 text-indigo-600 dark:text-indigo-400" aria-hidden="true" />
            <span>{t.tryExamplesTitle}</span>
          </div>
          <div className="mt-2.5 flex flex-wrap gap-2">
            {EXAMPLE_MESSAGES.map((ex) => (
              <button
                key={ex.id}
                type="button"
                onClick={() => handleTryExample(ex.text)}
                className={`rounded-full border px-3.5 py-1.5 text-sm font-medium transition focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                  ex.kind === 'legit'
                    ? 'border-emerald-300 bg-emerald-50 text-emerald-900 hover:bg-emerald-100 dark:border-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-200'
                    : 'border-slate-300 bg-slate-100 text-slate-800 hover:bg-slate-200 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700'
                }`}
              >
                {lang === 'hi' ? ex.labelHi : ex.labelEn}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Error / Rate-limit Alert */}
      {errorMsg && (
        <div
          role="alert"
          className={`rounded-2xl border p-4 text-base ${
            isRateLimited
              ? 'border-amber-400 bg-amber-50 text-amber-950 dark:border-amber-700 dark:bg-amber-950/50 dark:text-amber-100'
              : 'border-red-400 bg-red-50 text-red-950 dark:border-red-700 dark:bg-red-950/50 dark:text-red-100'
          }`}
        >
          {isRateLimited && <p className="font-bold">{t.rateLimitTitle}</p>}
          <p>{errorMsg}</p>
        </div>
      )}

      {/* Result View */}
      {result && <ResultView originalText={checkedText} result={result} t={t} />}
    </div>
  );
}
