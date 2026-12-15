import { render, screen, within } from '@testing-library/react';
import App from './App.jsx';

/** Run 099762c95233469883cf53e60c079ea4, TASK-002, AC-002: patient entry shows clinic branding and help. */
test('shows the clinic title and scheduling help without a fixture number by default', () => {
  render(<App />);

  const header = screen.getByRole('banner');
  expect(within(header).getByRole('link', { name: 'Clinic Online Scheduling' })).toBeTruthy();
  expect(screen.getByRole('heading', { level: 1, name: 'Schedule an appointment' })).toBeTruthy();

  const help = screen.getByRole('complementary', { name: 'Need help?' });
  expect(within(help).getByText(/clinic paperwork/)).toBeTruthy();
  expect(within(help).queryByRole('link', { name: /call/i })).toBeNull();
});

/** Run 099762c95233469883cf53e60c079ea4, TASK-002, AC-002: help shows the configured clinic phone. */
test('links the configured clinic phone in the help area', () => {
  render(<App clinicPhone="(202) 555-0100" />);

  const help = screen.getByRole('complementary', { name: 'Need help?' });
  const phone = within(help).getByRole('link', { name: 'Call (202) 555-0100' });
  expect(phone.getAttribute('href')).toBe('tel:2025550100');
});
