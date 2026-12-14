import { useEffect, useState } from 'react';
import { BookOpen, Globe, Moon, Shield, Sun } from 'lucide-react';
import { TRANSLATIONS, type Language } from './i18n/translations';
import { EducationPage } from './pages/EducationPage';
import { HomePage } from './pages/HomePage';

type ActiveTab = 'checker' | 'guide';

export function App() {
  const [lang, setLang] = useState<Language>('en');
  const [tab, setTab] = useState<ActiveTab>('checker');
  const [darkMode, setDarkMode] = useState<boolean>(false);

  const t = TRANSLATIONS[lang];

  useEffect(() => {
    const root = document.documentElement;
    if (darkMode) {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }, [darkMode]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      {/* Header */}
      <header className="no-print border-b border-slate-200 bg-white/95 backdrop-blur dark:border-slate-800 dark:bg-slate-900/95">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3.5">
          <div className="flex items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white">
              <Shield className="h-6 w-6" aria-hidden="true" />
            </div>
            <div>
              <span className="block text-lg font-extrabold leading-tight">{t.appName}</span>
              <span className="block text-xs text-slate-600 dark:text-slate-400">{t.tagline}</span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <nav aria-label="Main navigation" className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => setTab('checker')}
                aria-current={tab === 'checker' ? 'page' : undefined}
                className={`rounded-xl px-3.5 py-2 text-sm font-semibold transition ${
                  tab === 'checker'
                    ? 'bg-indigo-600 text-white'
                    : 'text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800'
                }`}
              >
                {t.navChecker}
              </button>
              <button
                type="button"
                onClick={() => setTab('guide')}
                aria-current={tab === 'guide' ? 'page' : undefined}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-sm font-semibold transition ${
                  tab === 'guide'
                    ? 'bg-indigo-600 text-white'
                    : 'text-slate-700 hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800'
                }`}
              >
                <BookOpen className="h-4 w-4" aria-hidden="true" />
                {t.navScamGuide}
              </button>
            </nav>

            <button
              type="button"
              onClick={() => setLang((prev) => (prev === 'en' ? 'hi' : 'en'))}
              aria-label="Toggle language between English and Hindi"
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 px-3 py-2 text-sm font-semibold hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
            >
              <Globe className="h-4 w-4" aria-hidden="true" />
              {lang === 'en' ? 'हिन्दी' : 'English'}
            </button>

            <button
              type="button"
              onClick={() => setDarkMode((prev) => !prev)}
              aria-label={darkMode ? t.lightMode : t.darkMode}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 px-3 py-2 text-sm font-semibold hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
            >
              {darkMode ? (
                <Sun className="h-4 w-4" aria-hidden="true" />
              ) : (
                <Moon className="h-4 w-4" aria-hidden="true" />
              )}
            </button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-6 sm:py-8">
        {tab === 'checker' ? <HomePage lang={lang} t={t} /> : <EducationPage lang={lang} t={t} />}
      </main>

      {/* Mandatory Disclaimer Footer */}
      <footer className="border-t border-slate-200 bg-white py-5 text-sm text-slate-600 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
        <div className="mx-auto max-w-5xl px-4">
          <p className="leading-relaxed">{t.footerDisclaimer}</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
