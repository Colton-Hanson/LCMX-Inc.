// Tests for the month filter on Balances. BalancesView is rendered directly with built data, so no backend is needed.
import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, vi } from 'vitest';
import { BalancesView } from '../src/pages/BalancesPage.jsx';
import { buildBalances } from '../src/lib/balances.js';

const balances = { group_balances: [{ group_id: 5, other_user_id: 2, net_amount: '60.00', you_owe: '0.00', owed_to_you: '60.00', expenses: [] }] };
const exp = (id, desc, at, share) => ({ id, group_id: 5, description: desc, amount: '100.00', paid_by: 1, created_at: at, shares: { 1: '0.00', 2: share } });
const expensesByGroup = { 5: [exp(1, 'October rent', '2026-10-02T12:00:00Z', '30.00'), exp(2, 'November pizza', '2026-11-04T12:00:00Z', '20.00'), exp(3, 'December gas', '2026-12-01T12:00:00Z', '10.00')] };
const data = {
  ...buildBalances({ balances, emailsByGroup: { 5: { 2: 'Maya' } }, groupNames: { 5: 'Lake House' }, expensesByGroup, myId: 1 }),
  namesByGroup: { 5: { 2: 'Maya' } }, emailsByGroup: {}, expensesByGroup, adminGroups: {}, groupIds: [5],
};

const renderView = () => render(
  <MemoryRouter>
    <BalancesView data={data} history={{ state: 'ready', list: [] }} myId={1} onRecord={vi.fn()} onChanged={vi.fn()} onRetryHistory={vi.fn()} />
  </MemoryRouter>
);

afterEach(() => vi.useRealTimers());

describe('Balances month filter', () => {
  it('opens on the current month when it has expenses, and on all months when it has none', () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date('2026-11-15T12:00:00Z'));
    renderView();
    expect(screen.getByRole('combobox', { name: 'Show expenses from' })).toHaveValue('2026-11');
    cleanup();
    vi.setSystemTime(new Date('2027-03-15T12:00:00Z')); // a month with nothing in it
    renderView();
    expect(screen.getByRole('combobox', { name: 'Show expenses from' })).toHaveValue('');
  });

  it('offers the months that have expenses, newest first', async () => {
    renderView();
    const select = screen.getByRole('combobox', { name: 'Show expenses from' });
    expect(within(select).getAllByRole('option').map((o) => o.textContent)).toEqual(['All months', 'December 2026', 'November 2026', 'October 2026']);
  });

  it('shows only that month under each person, with what that month adds, and says so', async () => {
    const user = userEvent.setup();
    renderView();
    const list = screen.getByRole('region', { name: 'Who owes you' });
    await user.selectOptions(screen.getByRole('combobox', { name: 'Show expenses from' }), 'All months');
    expect(within(list).getByText('+$60.00')).toBeInTheDocument();
    await user.selectOptions(screen.getByRole('combobox', { name: 'Show expenses from' }), 'November 2026');
    expect(within(list).getByText('+$20.00')).toBeInTheDocument();
    expect(within(list).queryByText('+$60.00')).not.toBeInTheDocument();
    expect(screen.getByText(/This month only/)).toBeInTheDocument();
    await user.click(within(list).getByRole('button', { name: 'Expand all' }));
    expect(within(list).getByText('November pizza')).toBeInTheDocument();
    expect(within(list).queryByText('October rent')).not.toBeInTheDocument();
    await user.selectOptions(screen.getByRole('combobox', { name: 'Show expenses from' }), 'All months');
    expect(within(list).getByText('+$60.00')).toBeInTheDocument();
  });
});
