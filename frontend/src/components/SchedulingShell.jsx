import { useId, useState } from 'react';

function ClinicMark() {
  return (
    <svg className="clinic-mark" viewBox="0 0 40 40" aria-hidden="true">
      <rect width="40" height="40" rx="12" fill="currentColor" />
      <path d="M20 11v18m-9-9h18" fill="none" stroke="var(--on-accent)" strokeWidth="2" />
    </svg>
  );
}

function CalendarArtwork() {
  return (
    <svg className="calendar-art" viewBox="0 0 260 180" aria-hidden="true">
      <circle cx="145" cy="88" r="75" fill="var(--art-halo)" />
      <path d="M49 51v20m-10-10h20m154 53v16m-8-8h16m-24-88v12m-6-6h12" />
      <g transform="rotate(-9 133 90)">
        <rect x="76" y="44" width="116" height="96" rx="13" fill="var(--surface)" />
        <path d="M76 70h116m-88-34v16m60-16v16" />
        <path d="M98 88h8m14 0h8m14 0h8m14 0h8m-74 18h8m14 0h8m-30 18h8m14 0h8" />
        <circle cx="154" cy="113" r="15" fill="currentColor" />
        <path d="m148 113 4 4 8-9" stroke="var(--on-accent)" />
      </g>
    </svg>
  );
}

function HelpCard({ clinicPhone }) {
  const label = clinicPhone?.trim();
  const dialNumber = label?.replace(/[\s().-]/g, '');
  const hasPhone = /^\+?\d{7,15}$/.test(dialNumber ?? '');

  return (
    <aside
      className="help-card"
      aria-labelledby="scheduling-help-title"
      id="scheduling-help"
      tabIndex={-1}
    >
      <span className="help-mark" aria-hidden="true">?</span>
      <h2 id="scheduling-help-title">Need help?</h2>
      <p>Our scheduling team can help you book or change an appointment.</p>
      {hasPhone ? (
        <a className="phone-link" href={`tel:${dialNumber}`}>Call {label}</a>
      ) : (
        <p>Use the phone number on your clinic paperwork to reach the scheduling team.</p>
      )}
    </aside>
  );
}

export function Progress({ steps, currentStep }) {
  return (
    <ol className="progress" aria-label="Scheduling progress">
      {steps.map((step, index) => (
        <li key={step} aria-current={index === currentStep ? 'step' : undefined}>
          <span className="step-number" aria-hidden="true">{index + 1}</span>
          {step}
        </li>
      ))}
    </ol>
  );
}

export function SchedulingPanel({ title, children }) {
  const titleId = useId();

  return (
    <section className="scheduling-panel" aria-labelledby={titleId}>
      <h2 id={titleId}>{title}</h2>
      {children}
    </section>
  );
}

export default function SchedulingShell({
  clinicTitle,
  clinicPhone,
  heroDescription = 'Find a time for your next routine visit, or get help from our scheduling team.',
  children,
}) {
  const [theme, setTheme] = useState(null);

  function toggleTheme() {
    const systemTheme = window.matchMedia('(prefers-color-scheme: dark)').matches
      ? 'dark' : 'light';
    setTheme((current) => ((current ?? systemTheme) === 'dark' ? 'light' : 'dark'));
  }

  return (
    <div className="scheduling-shell" data-theme={theme}>
      <a className="skip-link" href="#main-content">Skip to main content</a>
      <header className="site-header">
        <div className="content-width header-inner">
          <a className="brand" href="/">
            <ClinicMark />
            <span>{clinicTitle}</span>
          </a>
          <nav aria-label="Patient navigation">
            <a href="#main-content">Schedule</a>
            <a href="#scheduling-help">Help</a>
          </nav>
          <button className="theme-toggle" type="button" onClick={toggleTheme}>
            <span aria-hidden="true">◐</span>
            {theme ? `Use ${theme === 'dark' ? 'light' : 'dark'} theme` : 'Toggle theme'}
          </button>
        </div>
      </header>
      <main className="content-width page-content" id="main-content" tabIndex={-1}>
        <section className="hero" aria-labelledby="page-title">
          <div className="hero-copy">
            <p className="eyebrow">Patient scheduling</p>
            <h1 id="page-title">Schedule an appointment</h1>
            <p>{heroDescription}</p>
          </div>
          <CalendarArtwork />
        </section>
        <div className="scheduling-grid">
          <div className="scheduling-flow">{children}</div>
          <HelpCard clinicPhone={clinicPhone} />
        </div>
      </main>
      <footer className="site-footer">
        <div className="content-width footer-inner">
          <span>{clinicTitle}</span>
          <a href="#scheduling-help">Scheduling help</a>
        </div>
      </footer>
    </div>
  );
}
