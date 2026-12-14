import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import App from './App';
import type { CheckResponse } from './types/api';

const MOCK_SCAM_RESPONSE: CheckResponse = {
  verdict: 'likely_scam',
  verdict_label: 'Likely scam',
  score: 88,
  confidence: 'high',
  reasons: [
    {
      id: 'fake_kyc_pan_update',
      category: 'fake_kyc',
      title: 'Fake KYC or PAN update alert',
      explanation: 'Banks never ask you to update KYC via random SMS links.',
      severity: 'high',
    },
  ],
  highlights: [
    {
      start: 27,
      end: 37,
      rule_id: 'fake_kyc_pan_update',
      title: 'Fake KYC or PAN update alert',
      explanation: 'Banks never ask you to update KYC via random SMS links.',
      severity: 'high',
    },
  ],
  links: [
    {
      display_url: 'hxxps://sbi-kyc-update[.]xyz/verify',
      registrable_domain: 'sbi-kyc-update.xyz',
      signals: ["Uses 'State Bank of India (SBI)' brand name inside unrelated domain"],
      reputation: 'unavailable',
      reputation_source: null,
      domain_age_days: null,
      domain_age_status: 'unknown',
      lookalike_of: 'State Bank of India (SBI)',
      is_official_brand_domain: false,
    },
  ],
  advice: ['Do not click any link.', 'Call 1930 if scammed.'],
  skipped_checks: ['Google Safe Browsing (API key not configured)'],
  ml_probability: 0.96,
  disclaimer: 'Helper tool only. Call 1930 if scammed.',
};

describe('ScamShield India Frontend', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders result view, highlights, defanged link, and handles feedback flow', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith('/api/check')) {
        return new Response(JSON.stringify(MOCK_SCAM_RESPONSE), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      }
      if (url.endsWith('/api/feedback')) {
        return new Response(JSON.stringify({ status: 'recorded', stored_redacted_text: true }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      }
      return new Response('{}', { status: 404 });
    });

    const user = userEvent.setup();
    render(<App />);

    const textarea = screen.getByLabelText(/Paste the suspicious message/i);
    await user.type(textarea, 'Dear customer, update your KYC now at https://sbi-kyc-update.xyz/verify');
    await user.click(screen.getByRole('button', { name: /Check Message/i }));

    await waitFor(() => {
      expect(screen.getByTestId('verdict-heading')).toHaveTextContent(/Likely scam/i);
    });

    expect(screen.getByTestId('highlighted-message-box')).toBeInTheDocument();
    expect(screen.getByText('hxxps://sbi-kyc-update[.]xyz/verify')).toBeInTheDocument();
    expect(screen.getAllByText(/1930/).length).toBeGreaterThan(0);

    // Feedback flow
    await user.click(screen.getByRole('button', { name: /Yes, accurate/i }));
    await user.click(screen.getByRole('checkbox'));
    await user.click(screen.getByRole('button', { name: /Send Feedback/i }));

    await waitFor(() => {
      expect(screen.getByTestId('feedback-thanks')).toBeInTheDocument();
    });
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it('toggles language to Hindi and opens education guide', async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole('button', { name: /Toggle language/i }));
    expect(screen.getByText(/क्या यह मैसेज असली है या ठगी/i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /भारत में आम ऑनलाइन ठगी/i }));
    expect(screen.getByText(/भारत में आम ऑनलाइन ठगी — परिवार सुरक्षा गाइड/i)).toBeInTheDocument();
  });

  it('shows friendly validation on empty input', async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByRole('button', { name: /Check Message/i }));
    expect(screen.getByRole('alert')).toHaveTextContent(/Please paste a message or link/i);
  });
});
