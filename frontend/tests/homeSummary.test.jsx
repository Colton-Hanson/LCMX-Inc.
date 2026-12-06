// Tests for the top of Home: the three balance cards (they open Balances) and the Recent activity column.
// The API modules are mocked, so no backend is needed.
import { render, screen, within } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { vi } from 'vitest';
import HomePage from '../src/pages/HomePage.jsx';
import RequireAuth from '../src/components/RequireAuth.jsx';
import * as api from '../src/api/auth.js';
import * as groupsApi from '../src/api/groups.js';
import * as expensesApi from '../src/api/expenses.js';
import * as analysisApi from '../src/api/analysis.js';
import * as adminApi from '../src/api/admin.js';
import { checkA11y } from './a11y.js';

vi.mock('../src/api/auth.js');
vi.mock('../src/api/groups.js');
vi.mock('../src/api/expenses.js');
vi.mock('../src/api/analysis.js');
vi.mock('../src/api/admin.js');

const ok = (data) => ({ ok: true, status: 200, data });
const members = [{ id: 1, name: 'Sam Rivera', email: 's@x.edu' }, { id: 2, name: 'Maya Lee', email: 'm@x.edu' }, { id: 3, name: 'Bo Chen', email: 'b@x.edu' }];

function renderHome() {
  return render(
    <MemoryRouter initialEntries={['/home']}>
      <Routes>
        <Route element={<RequireAuth />}>
          <Route path="/home" element={<HomePage />} />
          <Route path="/balances" element={<h1>BALANCES PAGE</h1>} />
          <Route path="/report" element={<h1>REPORT PAGE</h1>} />
        </Route>
      </Routes>
    </MemoryRouter>
  );
}

beforeEach(() => {
  vi.resetAllMocks();
  api.getProfile.mockResolvedValue(ok({ id: 1, name: 'Sam Rivera', email: 's@x.edu' }));
  groupsApi.getMyGroups.mockResolvedValue(ok([{ id: 5, name: 'Lake House', group_type: 'outing', created_by: 1, members }]));
  groupsApi.getPendingInvitations.mockResolvedValue(ok([]));
  expensesApi.getBalances.mockResolvedValue(ok({ group_balances: [
    { group_id: 5, other_user_id: 2, net_amount: '-10.00', you_owe: '10.00', owed_to_you: '0.00', expenses: [] },
    { group_id: 5, other_user_id: 3, net_amount: '25.50', you_owe: '0.00', owed_to_you: '25.50', expenses: [] },
  ] }));
  analysisApi.getGroupAnalysis.mockResolvedValue(ok({ total: '200.00', member_metrics: [{ user_id: 1, share_amount: '60.00' }] }));
  adminApi.getActivity.mockResolvedValue(ok([
    { kind: 'expense', id: 9, activity_id: 1, event_type: 'expense_created', actor_id: 2, title: 'Pizza night', group_name: 'Lake House', amount: '43.90', at: '2026-12-05T18:00:00Z' },
    { kind: 'settlement', id: 3, activity_id: 2, event_type: 'settlement_recorded', actor_id: 1, title: 'Payment', group_name: 'Lake House', amount: '12.78', at: '2026-12-04T18:00:00Z' },
  ]));
});

describe('Home balance cards and recent activity', () => {
  it('shows what people owe you, what you owe, and this month, and the first two open Balances', async () => {
    renderHome();
    const owed = await screen.findByRole('link', { name: /Owed to you/ });
    expect(owed).toHaveTextContent('+$25.50');
    expect(owed).toHaveTextContent('1 person owes you across your groups');
    expect(owed).toHaveAttribute('href', '/balances');
    const owe = screen.getByRole('link', { name: /You owe/ });
    expect(owe).toHaveTextContent('−$10.00');
    expect(owe).toHaveTextContent('You owe Maya L.');
    expect(owe).toHaveAttribute('href', '/balances');
    const month = screen.getByRole('link', { name: /so far/ });
    expect(month).toHaveTextContent('$60.00');
    expect(month).toHaveTextContent('your share of $200.00 shared');
    expect(month.getAttribute('href')).toMatch(/^\/report\?from=\d{4}-\d{2}&to=\d{4}-\d{2}$/);
  });

  it('lists recent activity with who did it', async () => {
    renderHome();
    const panel = await screen.findByRole('complementary', { name: 'Recent activity' });
    expect(await within(panel).findByText('Maya L.')).toBeInTheDocument();
    expect(within(panel).getByText('Pizza night')).toBeInTheDocument();
    expect(within(panel).getByText('$43.90')).toBeInTheDocument();
    expect(within(panel).getByText(/You/)).toBeInTheDocument();
    expect(within(panel).getByRole('link', { name: 'See all' })).toHaveAttribute('href', '/activity');
  });

  it('keeps the rest of Home when the balances cannot be loaded', async () => {
    expensesApi.getBalances.mockResolvedValue({ ok: false, status: 0, network: true });
    renderHome();
    expect(await screen.findByRole('heading', { name: 'Add an expense' })).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Owed to you/ })).not.toBeInTheDocument();
  });

  it('has no accessibility violations', async () => {
    renderHome();
    await screen.findByRole('link', { name: /Owed to you/ });
    expect(await checkA11y()).toHaveNoViolations();
  });
});
