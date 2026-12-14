import { useState } from 'react';
import type { HighlightSpan, SeverityType } from '../types/api';

interface HighlightedMessageProps {
  text: string;
  highlights: HighlightSpan[];
}

interface Segment {
  start: number;
  end: number;
  highlight?: HighlightSpan;
}

const SEVERITY_STYLE: Record<SeverityType, string> = {
  critical:
    'bg-red-200/80 text-red-950 border-b-2 border-red-600 dark:bg-red-900/60 dark:text-red-100 dark:border-red-400',
  high: 'bg-amber-200/80 text-amber-950 border-b-2 border-amber-600 dark:bg-amber-900/60 dark:text-amber-100 dark:border-amber-400',
  medium:
    'bg-yellow-200/80 text-yellow-950 border-b-2 border-yellow-600 dark:bg-yellow-900/50 dark:text-yellow-100 dark:border-yellow-400',
  low: 'bg-slate-200 text-slate-900 border-b-2 border-slate-500 dark:bg-slate-700 dark:text-slate-100',
  positive:
    'bg-emerald-200/80 text-emerald-950 border-b-2 border-emerald-600 dark:bg-emerald-900/60 dark:text-emerald-100 dark:border-emerald-400',
};

const SEVERITY_PRIORITY: Record<SeverityType, number> = {
  critical: 5,
  high: 4,
  medium: 3,
  low: 2,
  positive: 1,
};

function buildNonOverlappingSegments(text: string, highlights: HighlightSpan[]): Segment[] {
  if (!text) return [];
  const valid = highlights
    .filter((h) => h.start >= 0 && h.end > h.start && h.end <= text.length)
    .sort((a, b) => a.start - b.start || SEVERITY_PRIORITY[b.severity] - SEVERITY_PRIORITY[a.severity]);

  const accepted: HighlightSpan[] = [];
  for (const h of valid) {
    const last = accepted[accepted.length - 1];
    if (!last || h.start >= last.end) {
      accepted.push(h);
    } else if (SEVERITY_PRIORITY[h.severity] > SEVERITY_PRIORITY[last.severity] && h.start === last.start) {
      accepted[accepted.length - 1] = h;
    }
  }

  const segments: Segment[] = [];
  let cursor = 0;
  for (const h of accepted) {
    if (h.start > cursor) {
      segments.push({ start: cursor, end: h.start });
    }
    segments.push({ start: h.start, end: h.end, highlight: h });
    cursor = h.end;
  }
  if (cursor < text.length) {
    segments.push({ start: cursor, end: text.length });
  }
  return segments;
}

export function HighlightedMessage({ text, highlights }: HighlightedMessageProps) {
  const [activeSpan, setActiveSpan] = useState<HighlightSpan | null>(null);
  const segments = buildNonOverlappingSegments(text, highlights);

  return (
    <div className="space-y-3">
      <div
        className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-base leading-relaxed whitespace-pre-wrap break-words dark:border-slate-700 dark:bg-slate-900/80"
        data-testid="highlighted-message-box"
      >
        {segments.map((seg) => {
          const chunk = text.slice(seg.start, seg.end);
          if (!seg.highlight) {
            return <span key={`${seg.start}-${seg.end}`}>{chunk}</span>;
          }
          const h = seg.highlight;
          return (
            <mark
              key={`${seg.start}-${seg.end}-${h.rule_id}`}
              tabIndex={0}
              title={`${h.title}: ${h.explanation}`}
              onMouseEnter={() => setActiveSpan(h)}
              onFocus={() => setActiveSpan(h)}
              onClick={() => setActiveSpan(h)}
              className={`cursor-help rounded px-1 py-0.5 font-medium outline-none focus:ring-2 focus:ring-indigo-500 ${SEVERITY_STYLE[h.severity]}`}
            >
              {chunk}
            </mark>
          );
        })}
      </div>

      {activeSpan && (
        <div
          role="status"
          className="rounded-lg border border-indigo-200 bg-indigo-50 p-3 text-sm text-indigo-950 dark:border-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-100"
        >
          <p className="font-semibold">{activeSpan.title}</p>
          <p className="mt-0.5">{activeSpan.explanation}</p>
        </div>
      )}
    </div>
  );
}
