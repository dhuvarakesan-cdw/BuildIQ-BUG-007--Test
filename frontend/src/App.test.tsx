import { expect, test } from '@jest/globals';
import { render, screen, within } from '@testing-library/react';

import App from './App';

/** Run 13ebb7b21a8842eca6761845120e6ef7 / TASK-001 / AC-001: Renders the heading without sign-in. */
test('shows My tasks in the main landmark on initial render', () => {
  render(<App />);

  const main = screen.getByRole('main');
  expect(within(main).getByRole('heading', { level: 1, name: 'My tasks' })).toBeTruthy();
});
