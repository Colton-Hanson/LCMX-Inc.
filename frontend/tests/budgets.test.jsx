// Tests for the budgets page. The API modules are mocked, so no backend is needed.
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { vi } from 'vitest';
import BudgetsPage from '../src/pages/BudgetsPage.jsx';
import RequireAuth from '../src/components/RequireAuth.jsx';
import * as authApi from '../src/api/auth.js';
import * as groupsApi from '../src/api/groups.js';
import * as budgetsApi from '../src/api/budgets.js';
import { budgetRows, effectiveDay } from '../src/lib/budgetRows.js';
import { currentMonth } from '../src/lib/months.js';
import { checkA11y } from './a11y.js';

vi.mock('../src/api/auth.js');
vi.mock('../src/api/groups.js');
vi.mock('../src/api/budgets.js');

const ok = (data) => ({ ok: true, status: 200, data });
const goal = (limit, spent, extra = {}) => ({
  per_person: false, member_progress: {}, limit_amount: limit, total_limit_amount: limit,
  effective_on: '2026-12-01', spent_since_effective_on: spent, remaining: '0', percent_used: '0', over_budget: false, ...extra,
});
const budget = (goals) => ({ month: '2026-12', spent_this_month: '0.00', goals, history: [] });
const groups = [
  { id: 1, name: 'Apartment 4B', members: [{ id: 1, name: 'Sam', is_admin: true }] },
  { id: 2, name: 'Lake Weekend', members: [{ id: 1, name: 'Sam', is_admin: false }] },
];

function renderAt(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route element={<RequireAuth />}>
          <Route path="/budgets" element={<BudgetsPage />} />
        </Route>
        <Route path="/login" element={<h1>LOGIN PAGE</h1>} />
      </Routes>
    </MemoryRouter>
  );
}

beforeEach(() => {
  vi.resetAllMocks();
  authApi.getProfile.mockResolvedValue(ok({ id: 1, email: 's@x.edu' }));
  groupsApi.getMyGroups.mockResolvedValue(ok(groups));
  groupsApi.getPendingInvitations?.mockResolvedValue?.(ok([]));
});

describe('Budgets page', () => {
  it('shows personal goals with progress and an over-goal warning', async () => {
    budgetsApi.getBudget.mockResolvedValue(ok(budget({ food: goal('100.00', '40.00'), fun: goal('50.00', '75.00') })));
    renderAt('/budgets');
    expect(await screen.findByText('$60.00 left')).toBeInTheDocument();
    expect(screen.getByText('$25.00 over the goal')).toBeInTheDocument();
    expect(screen.getByRole('img', { name: 'Food: $40.00 of $100.00, 40 percent of the goal' })).toBeInTheDocument();
    expect(screen.getByText(/never blocks a purchase/)).toBeInTheDocument();
    expect(budgetsApi.getBudget).toHaveBeenCalledWith(null, currentMonth());
    expect(await checkA11y()).toHaveNoViolations();
  });

  it('saves a goal and rejects a bad amount first', async () => {
    budgetsApi.getBudget.mockResolvedValue(ok(budget({})));
    budgetsApi.saveGoal.mockResolvedValue(ok(budget({})));
    renderAt('/budgets');
    expect(await screen.findByText(/No goals set/)).toBeInTheDocument();
    await userEvent.type(screen.getByLabelText('Monthly goal'), 'abc');
    await userEvent.click(screen.getByRole('button', { name: 'Save goal' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('greater than $0.00');
    expect(budgetsApi.saveGoal).not.toHaveBeenCalled();
    await userEvent.clear(screen.getByLabelText('Monthly goal'));
    await userEvent.type(screen.getByLabelText('Monthly goal'), '$200');
    await userEvent.click(screen.getByRole('button', { name: 'Save goal' }));
    expect(await screen.findByText('Saved a $200.00 goal for Food.')).toBeInTheDocument();
    expect(budgetsApi.saveGoal).toHaveBeenCalledWith(null, currentMonth(), 'food', expect.objectContaining({ limitAmount: '200.00', perPerson: false }));
  });

  it('hides the form for a group where you are not an admin', async () => {
    budgetsApi.getBudget.mockResolvedValue(ok(budget({})));
    renderAt('/budgets?g=2');
    expect(await screen.findByText('Only a group admin can set this group’s goals.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Save goal' })).not.toBeInTheDocument();
  });

  it('sends a 401 to the login page', async () => {
    budgetsApi.getBudget.mockResolvedValue({ ok: false, status: 401, data: null });
    renderAt('/budgets');
    expect(await screen.findByText('LOGIN PAGE')).toBeInTheDocument();
  });
});

describe('Budget rows', () => {
  it('uses your share for per-person goals', () => {
    const rows = budgetRows(budget({ food: goal('30.00', '90.00', { per_person: true, member_progress: { 1: { spent_since_effective_on: '35.00' } } }) }), { perPerson: true, myId: 1 });
    expect(rows[0]).toMatchObject({ name: 'Food', spent: 3500, goal: 3000, over: true, status: '$5.00 over the goal' });
  });

  it('counts from today in this month and the 1st in a later month', () => {
    expect(effectiveDay('2026-12', '2026-12-06')).toBe('2026-12-06');
    expect(effectiveDay('2027-01', '2026-12-06')).toBe('2027-01-01');
  });
});
