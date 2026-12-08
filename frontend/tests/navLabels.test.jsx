// Tests for the top nav labels: full names for screen readers, short labels for phones.
import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { vi } from 'vitest';
import AppHeader from '../src/components/AppHeader.jsx';
import * as api from '../src/api/notifications.js';

vi.mock('../src/api/notifications.js');

const ok = (data) => ({ ok: true, status: 200, data });

beforeEach(() => {
  vi.resetAllMocks();
  api.getUnreadCount.mockResolvedValue(ok({ unread_count: 0 }));
  api.getNotifications.mockResolvedValue(ok([]));
});

describe('Top nav labels', () => {
  it('keeps the full name and adds a short phone label', async () => {
    render(<MemoryRouter><AppHeader user={{ id: 1, name: 'Sam', email: 'sam@umkc.edu' }} /></MemoryRouter>);
    const pairs = [['Home', 'HM'], ['Groups', 'GRP'], ['Balances', 'BAL'], ['Budgets', 'BGT'], ['Monthly Report', 'RPT'], ['Activity', 'ACT']];
    // Order matches the mockup, with Activity last.
    const links = within(screen.getByRole('navigation', { name: 'Main' })).getAllByRole('link');
    expect(links.map((l) => l.querySelector('.nav-full').textContent)).toEqual(pairs.map(([full]) => full));
    for (const [full, short] of pairs) {
      const link = screen.getByRole('link', { name: new RegExp(`${full}$`) });
      expect(link).not.toHaveAttribute('aria-label'); // an aria-label would hide the visible short text from voice control
      // Home is the pie mark on a phone (no letters); the others show their letters.
      if (full === 'Home') expect(link.querySelector('.nav-short svg')).toBeInTheDocument();
      else expect(link.querySelector('.nav-short')).toHaveTextContent(short);
      // On a phone the visible text is the short label, and the hidden full name follows it ("GRP Groups").
      expect(link.querySelector('.nav-hidden-name')).toHaveTextContent(full);
    }
    await screen.findByRole('button', { name: /Notifications/ });
    // The word is on the profile button so Settings and Log out are easier to find (DAD-1).
    const account = screen.getByRole('button', { name: /Account menu/ });
    expect(account.querySelector('.account-label')).toHaveTextContent('Account');
  });
});
