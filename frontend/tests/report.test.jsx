// Tests for the Monthly Report page (the mockup's Analysis page) and its helpers.
// The API modules are mocked, so no backend is needed.

import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { vi } from 'vitest';
import App from '../src/App.jsx';
import * as authApi from '../src/api/auth.js';
import * as groupsApi from '../src/api/groups.js';
import * as expensesApi from '../src/api/expenses.js';
import * as analysisApi from '../src/api/analysis.js';
import * as budgetsApi from '../src/api/budgets.js';
import * as receiptsApi from '../src/api/receipts.js';
import * as notificationsApi from '../src/api/notifications.js';
import { currentMonth, expensesInRange, formatPercent, monthCount, rangeDates, validateRange, categoryRows } from '../src/lib/report.js';
import { choiceValue, nameColumns, owesRows, repeatText, rangeChoices, shortDay, weekTrend, wheelSlices } from '../src/lib/reportView.js';
import { checkA11y } from './a11y.js';

vi.mock('../src/api/auth.js');
vi.mock('../src/api/groups.js');
vi.mock('../src/api/expenses.js');
vi.mock('../src/api/analysis.js');
vi.mock('../src/api/budgets.js');
vi.mock('../src/api/receipts.js');
vi.mock('../src/api/notifications.js');

const ok = (data, status = 200) => ({ ok: true, status, data });
const fail = (status, data = {}) => ({ ok: false, status, data });
const month = currentMonth();

const members = [
  { id: 1, name: 'Sam Rivera', email: 'sam@x.edu', is_admin: true },
  { id: 2, name: 'Maya Lee', email: 'maya@x.edu', is_admin: false },
  { id: 3, name: 'Bo Chen', email: 'bo@x.edu', is_admin: false },
];
const groups = [
  { id: 5, name: 'Lake House', group_type: 'outing', created_by: 1, members },
  { id: 6, name: 'Quiet Group', group_type: 'family', created_by: 1, members: members.slice(0, 1) },
];

const analysis = (over = {}) => ({
  group_id: 5, start_month: month, end_month: month, expense_count: 3, total: '240.00',
  category_totals: { food: '150.00', groceries: '90.00' },
  months: [{ month, total: '240.00', category_totals: {} }],
  member_metrics: [
    { user_id: 1, name: 'Sam Rivera', paid_amount: '120.00', share_amount: '80.00', paid_percentage: '50.00', share_percentage: '33.33', configured_percentage: '34.00' },
    { user_id: 2, name: 'Maya Lee', paid_amount: '90.00', share_amount: '80.00', paid_percentage: '37.50', share_percentage: '33.33', configured_percentage: null },
    { user_id: 3, name: 'Bo Chen', paid_amount: '30.00', share_amount: '80.00', paid_percentage: '12.50', share_percentage: '33.33', configured_percentage: null },
  ],
  store_metrics: [{ store: 'Trader Joe’s', visits: 1, total: '120.00', average_spend: '120.00' }],
  ...over,
});
const exp = (id, description, paidBy, amount, shares, extra = {}) => ({
  id, group_id: 5, description, amount, paid_by: paidBy, created_at: `${month}-1${id}T12:00:00Z`, category: 'food',
  shares, receipt_id: null, is_receipt_linked: false, can_edit: false, can_delete: false, ...extra,
});
const list = () => [
  exp(1, 'Weekly groceries', 1, '120.00', { 1: '40.00', 2: '40.00', 3: '40.00' }, { receipt_id: 9, is_receipt_linked: true }),
  exp(2, 'Pizza night', 2, '90.00', { 1: '30.00', 2: '30.00', 3: '30.00' }),
  exp(3, 'Taxi', 3, '30.00', { 1: '10.00', 3: '20.00' }, { can_edit: true }),
];
const balances = { group_balances: [
  { group_id: 5, other_user_id: 2, net_amount: '-10.00', you_owe: '10.00', owed_to_you: '0.00' },
  { group_id: 5, other_user_id: 3, net_amount: '25.00', you_owe: '0.00', owed_to_you: '25.00' },
], overall_balances: [], total_net: '15.00' };

beforeEach(() => {
  vi.resetAllMocks();
  authApi.getProfile.mockResolvedValue(ok({ id: 1, name: 'Sam Rivera', email: 'sam@x.edu' }));
  groupsApi.getMyGroups.mockResolvedValue(ok(groups));
  groupsApi.getPendingInvitations.mockResolvedValue(ok([]));
  analysisApi.getGroupAnalysis.mockResolvedValue(ok(analysis()));
  expensesApi.getGroupExpenses.mockResolvedValue(ok(list()));
  expensesApi.getBalances.mockResolvedValue(ok(balances));
  budgetsApi.getBudget.mockResolvedValue(ok({ goals: {} }));
  notificationsApi.getUnreadCount.mockResolvedValue(ok({ unread_count: 0 }));
  notificationsApi.getNotifications.mockResolvedValue(ok([]));
  receiptsApi.getReceipt.mockResolvedValue(ok({
    store: 'Trader Joe’s', store_location: '1 Main St', receipt_date: `${month}-10`, subtotal: '110.00', tax: '10.00', total: '120.00',
    items: [{ id: 1, name: 'Eggs', quantity: 1, line_total: '110.00' }],
  }));
});

const open = async (path = '/report') => {
  render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);
  await screen.findByRole('heading', { name: 'Monthly Expense Report', level: 1 });
};
const rows = () => Array.from(document.querySelectorAll('li.xr'));
const rowOf = (text) => rows().find((r) => r.textContent.includes(text));

describe('Monthly Report helpers', () => {
  it('counts and validates month ranges', () => {
    expect(monthCount('2026-10', '2026-12')).toBe(3);
    expect(validateRange('2026-10', '2026-12')).toBe('');
    expect(validateRange('2026-12', '2026-10')).toMatch(/before/);
    expect(validateRange('2026-01', '2027-02')).toMatch(/at most 12/);
    expect(validateRange('', '2026-10')).toMatch(/first month/);
  });
  it('finds range dates and keeps expenses inside them', () => {
    expect(rangeDates('2028-02', '2028-02')).toEqual({ first: '2028-02-01', last: '2028-02-29' });
    const found = expensesInRange([{ created_at: '2026-09-30T23:00:00Z' }, { created_at: '2026-10-01T00:00:00Z' }], '2026-10', '2026-10');
    expect(found).toHaveLength(1);
  });
  it('sorts categories and formats percentages', () => {
    expect(categoryRows({ food: '30.00', groceries: '50.00' }).map((r) => r.percent)).toEqual([63, 38]);
    expect(formatPercent('37.50')).toBe('37.5%');
    expect(formatPercent(null)).toBe('–');
  });
  it('offers single months, quick ranges, and keeps a range that came from the address', () => {
    const choices = rangeChoices('2026-09', '2026-12', new Date(2026, 11, 6));
    expect(choices[0]).toEqual({ value: choiceValue('2026-09', '2026-12'), label: 'September 2026 to December 2026' });
    expect(choices.find((c) => c.label === 'December 2026').value).toBe('2026-12..2026-12');
    expect(choices.some((c) => c.label === 'Last 6 months' && c.value === '2026-07..2026-12')).toBe(true);
    expect(shortDay('2026-10-30T12:00:00Z')).toBe('Oct 30');
  });
  it('offers only the months that have expenses, and no quick ranges when there is just one', () => {
    const one = rangeChoices('2026-12', '2026-12', new Date(2026, 11, 6), ['2026-12']);
    expect(one.map((c) => c.label)).toEqual(['December 2026']);
    const two = rangeChoices('2026-12', '2026-12', new Date(2026, 11, 6), ['2026-12', '2026-10']);
    expect(two.map((c) => c.label)).toEqual(['December 2026', 'October 2026', 'Last 6 months', 'Last 12 months', 'All time']); // All time is last, and takes the place of "Last 3 months", which is the same range here
    expect(two.at(-1).value).toBe('2026-10..2026-12');
    // a history longer than 12 months is cut to the newest 12 (the server's limit)
    expect(rangeChoices('2026-12', '2026-12', new Date(2026, 11, 6), ['2026-12', '2025-01']).at(-1).value).toBe('2026-01..2026-12');
    // a range from the address that has no data is still shown, so the box never lies about what is on screen
    expect(rangeChoices('2025-01', '2025-01', new Date(2026, 11, 6), ['2026-12'])[0].label).toBe('January 2025');
  });
  it('says when an expense repeats monthly, with the next due date, and marks the copies', () => {
    expect(repeatText({ repeats_monthly: true, next_due_date: '2026-12-31' })).toBe('Repeats monthly · next due Dec 31');
    expect(repeatText({ repeats_monthly: true, next_due_date: null })).toBe('Repeats monthly');
    expect(repeatText({ repeats_monthly: false, recurrence_source_id: 12 })).toBe('Monthly copy');
    expect(repeatText({ repeats_monthly: false })).toBe('');
  });

  it('lays the names out in a tidy grid: 2 across for 3 or 4, 3 across for 5 to 9, 4 across after that', () => {
    expect([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 16].map(nameColumns)).toEqual([1, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4]);
  });

  it('draws wheel slices that add up to a full circle, with the percent inside and no lines', () => {
    const slices = wheelSlices([{ id: 1, cents: 5000 }, { id: 2, cents: 3000 }, { id: 3, cents: 2000 }]);
    expect(slices.map((s) => s.text)).toEqual(['50%', '30%', '20%']);
    expect(slices.every((s) => s.d.startsWith('M50 50 L'))).toBe(true);
    expect(wheelSlices([{ id: 1, cents: 1000 }])[0].whole).toBe(true);
    expect(wheelSlices([{ id: 1, cents: 0 }])).toEqual([]);
  });
  it('works out who owes what from the balances and compares weeks', () => {
    const result = owesRows({ balances, groupId: 5, members: members.map((m) => ({ ...m, name: m.name.split(' ')[0] })), myId: 1, expenses: list() });
    expect(result.map((r) => [r.member.name, r.direction, r.cents])).toEqual([['Bo', 'owes-you', 2500], ['Maya', 'you-owe', 1000]]);
    expect(result[0].list.map((x) => x.expense.description)).toEqual(['Weekly groceries']); // the one Sam paid that Bo is in
    expect(weekTrend([])).toBeNull();
    expect(weekTrend([{ created_at: '2026-10-30T10:00:00Z', amount: '50.00' }, { created_at: '2026-10-20T10:00:00Z', amount: '100.00' }]).percent).toBe(-50);
  });
});

describe('Monthly Report page', () => {
  it('asks for this month in the first group and shows the numbers', async () => {
    await open();
    expect(await screen.findByText('$240.00')).toBeInTheDocument();
    expect(analysisApi.getGroupAnalysis).toHaveBeenCalledWith(5, month, month);
    const summary = within(screen.getByRole('group', { name: 'Summary' }));
    expect(summary.getByText('$80.00')).toBeInTheDocument(); // your portion
    // In this report Sam's shares on Maya's and Bo's expenses are cancelled by theirs on his, so nothing is owed for it;
    // the running balance from the server ($10.00) is shown beside it.
    expect(summary.getByText(/Paid up/)).toBeInTheDocument();
    expect(summary.getByText(/Running balance, all months: \$10\.00/)).toBeInTheDocument();
    expect(screen.getByText('of expenses you paid (your split: 33%)')).toBeInTheDocument();
    expect(screen.getByText(/Biggest expense: Weekly groceries/)).toBeInTheDocument();
    expect(screen.getByText(/Split · Lake House ·/)).toBeInTheDocument();
  });

  it('colours your share red for people you come out owing in this report, green otherwise, grey for $0.00', async () => {
    // Maya paid Pizza (Sam's share 30) and Gas (Sam's share 60); Sam paid Groceries (Maya's share 40) -> Sam owes Maya 50.
    expensesApi.getGroupExpenses.mockResolvedValue(ok([...list(), exp(4, 'Gas', 2, '100.00', { 1: '60.00', 2: '40.00' })]));
    await open();
    await screen.findByText('Pizza night');
    const share = (text) => rowOf(text).querySelector('.xs');
    expect(share('Pizza night')).toHaveClass('owe');
    expect(share('Pizza night')).toHaveTextContent('You still owe, your share $30.00');
    expect(share('Gas')).toHaveClass('owe');
    expect(share('Weekly groceries')).not.toHaveClass('owe'); // Sam paid it himself
    expect(share('Taxi')).not.toHaveClass('owe'); // Bo paid it, but Bo's shares on Sam's expenses cancel it
  });

  it('"You still owe" is the exact amount for the report, with the running balance beside it', async () => {
    // The fixture's expenses: Sam owes Maya 30 (Pizza) and Bo 20 (Taxi) and is owed 40 by each of them for Groceries, so he owes nobody.
    expensesApi.getGroupExpenses.mockResolvedValue(ok([...list(), exp(4, 'Gas', 2, '100.00', { 1: '60.00', 2: '40.00' })]));
    expensesApi.getBalances.mockResolvedValue(ok({ group_balances: [{ group_id: 5, other_user_id: 2, net_amount: '-100.00', you_owe: '100.00', owed_to_you: '0.00' }], overall_balances: [], total_net: '-100.00' }));
    await open();
    const card = (await screen.findByText('You still owe')).closest('.sc1');
    expect(card).toHaveTextContent('$50.00'); // Maya: 30 + 60 - 40
    expect(card).toHaveTextContent('Running balance, all months: $100.00');
  });

  it('says Paid up when you owe nothing', async () => {
    expensesApi.getBalances.mockResolvedValue(ok({ group_balances: [], overall_balances: [], total_net: '0.00' }));
    await open();
    expect(await screen.findByText(/Paid up/)).toBeInTheDocument();
  });

  it('lists the expenses with who paid, the total and your share, newest first', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    expect(rows().map((r) => r.querySelector('.xe b').textContent)).toEqual(['Taxi', 'Pizza night', 'Weekly groceries']);
    const taxi = within(rows()[0]);
    expect(taxi.getByText('Bo paid')).toBeInTheDocument();
    expect(taxi.getByText(/\$30\.00/)).toBeInTheDocument();
    expect(taxi.getByText(/\$10\.00/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Sorted newest first/ }));
    expect(rows()[0]).toHaveTextContent('Weekly groceries');
  });

  it('filters with the chips and the search box', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    const count = () => rows().length;
    expect(count()).toBe(3);
    await user.click(screen.getByRole('button', { name: /Has receipt/ }));
    expect(count()).toBe(1);
    await user.click(screen.getByRole('button', { name: /You paid/ }));
    expect(count()).toBe(1); // Sam paid the groceries
    await user.click(screen.getByRole('button', { name: /Over \$100/ }));
    expect(count()).toBe(1);
    await user.click(screen.getByRole('button', { name: /^All/ }));
    await user.type(screen.getByLabelText('Search expenses'), 'pizza');
    expect(count()).toBe(1);
    await user.clear(screen.getByLabelText('Search expenses'));
    await user.type(screen.getByLabelText('Search expenses'), 'zzz');
    expect(await screen.findByText(/No expenses match/)).toBeInTheDocument();
  });

  it('turns daily totals on and off', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    const toggle = screen.getByRole('switch', { name: /Daily totals/ });
    expect(toggle).toHaveAttribute('aria-checked', 'false');
    await user.click(toggle);
    expect(toggle).toHaveAttribute('aria-checked', 'true');
    expect(document.querySelector('.scroll')).toHaveClass('daily');
    expect(screen.getAllByText(/1 expense · /).length).toBeGreaterThan(0);
  });

  it('opens a row: a wheel with one slice per person and the same numbers as text, with no leader lines', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    const pizza = rowOf('Pizza night');
    const arrow = within(pizza).getByRole('button', { name: 'Details for Pizza night' });
    expect(arrow).toHaveAttribute('aria-expanded', 'false');
    await user.click(arrow);
    expect(arrow).toHaveAttribute('aria-expanded', 'true');
    expect(within(pizza).getByText('Split evenly, 3 people')).toBeInTheDocument();
    expect(within(pizza).getByText('Owe Maya on this expense:')).toBeInTheDocument();
    const slices = within(pizza).getAllByRole('img', { name: /: \$30\.00, 33\.3%/ });
    expect(slices).toHaveLength(3);
    expect(slices[0]).toHaveAttribute('aria-label', expect.stringContaining('Owes Maya $30.00'));
    expect(pizza.querySelector('line, polyline')).toBeNull();
    expect(within(pizza).getByRole('list', { name: 'Each person’s share' })).toHaveTextContent('Bo');
    expect(within(pizza).getByText('You owe Maya $30.00')).toBeInTheDocument();
  });

  it('shows a tip with the name, amount and percent when a slice is hovered', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Taxi');
    await user.click(within(rowOf('Taxi')).getByRole('button', { name: 'Details for Taxi' }));
    const slice = within(rowOf('Taxi')).getAllByRole('img').find((s) => /^Bo:/.test(s.getAttribute('aria-label')));
    await user.hover(slice);
    expect(await screen.findByText((_, el) => el?.classList.contains('rp-tip') && /Bo · \$20\.00 · 67%/.test(el.textContent))).toBeInTheDocument();
    expect(screen.getByText('Paid the whole $30.00; the others owe $10.00')).toBeInTheDocument();
    await user.unhover(slice);
    await waitFor(() => expect(document.querySelector('.rp-tip')).toBeNull());
  });

  it('shows the tip as soon as a finger touches or slides over a slice, with no tap needed', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Taxi');
    await user.click(within(rowOf('Taxi')).getByRole('button', { name: 'Details for Taxi' }));
    const slices = within(rowOf('Taxi')).getAllByRole('img').filter((s) => s.hasAttribute('data-slice'));
    const svg = slices[0].closest('svg');
    const at = (slice) => { document.elementFromPoint = () => slice; };
    at(slices[0]);
    fireEvent.pointerDown(svg, { pointerType: 'touch', clientX: 40, clientY: 60 });
    const firstName = slices[0].getAttribute('aria-label').split(':')[0];
    expect(await screen.findByText((_, el) => el?.classList.contains('rp-tip') && el.textContent.startsWith(firstName))).toHaveClass('rp-tip--touch');
    // sliding the finger onto the other slice moves the tip to that person
    at(slices[1]);
    fireEvent.pointerMove(svg, { pointerType: 'touch', clientX: 80, clientY: 60 });
    const secondName = slices[1].getAttribute('aria-label').split(':')[0];
    expect(await screen.findByText((_, el) => el?.classList.contains('rp-tip') && el.textContent.startsWith(secondName))).toBeInTheDocument();
    // touching somewhere else puts it away
    fireEvent.pointerDown(document.body, { pointerType: 'touch' });
    await waitFor(() => expect(document.querySelector('.rp-tip')).toBeNull());
  });

  it('offers Edit expense only where the server says you can edit a typed expense', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Taxi');
    await user.click(within(rowOf('Taxi')).getByRole('button', { name: 'Details for Taxi' }));
    expect(within(rowOf('Taxi')).getByRole('button', { name: 'Edit expense' })).toBeInTheDocument();
    await user.click(within(rowOf('Weekly')).getByRole('button', { name: 'Details for Weekly groceries' }));
    expect(within(rowOf('Weekly')).queryByRole('button', { name: 'Edit expense' })).not.toBeInTheDocument();
    expect(within(rowOf('Weekly')).getByRole('button', { name: 'See Receipt' })).toBeInTheDocument();
  });

  it('opens the real receipt slip from the receipt icon', async () => {
    const user = userEvent.setup();
    await open();
    await user.click(await screen.findByRole('button', { name: 'View receipt for Weekly groceries' }));
    expect(receiptsApi.getReceipt).toHaveBeenCalledWith(9);
    const dialog = await screen.findByRole('dialog', { name: 'Receipt' });
    expect(await within(dialog).findByText('EGGS')).toBeInTheDocument();
    expect(within(dialog).getByText('TAX')).toBeInTheDocument();
    expect(within(dialog).getAllByText('120.00').length).toBeGreaterThan(0);
    await user.click(within(dialog).getByRole('button', { name: 'Close' }));
    expect(screen.queryByRole('dialog', { name: 'Receipt' })).not.toBeInTheDocument();
  });

  it('Who owes what still: lists people, opens a window with a search, and a row jumps to the expense', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    const view = screen.getByRole('button', { name: /Who owes what still/ });
    expect(view).toHaveTextContent('2 people');
    await user.click(view);
    expect(await screen.findByText(/owed to you/)).toBeInTheDocument();
    const boRow = screen.getByText('Bo', { selector: '.pn' }).closest('.po');
    await user.click(within(boRow).getByRole('button', { name: '1 expense' })); // Bo owes you on one expense
    const popup = await screen.findByRole('dialog', { name: /open expenses/ });
    expect(within(popup).getByText(/still owes you \$25\.00/)).toBeInTheDocument();
    await user.type(within(popup).getByLabelText(/Search/), 'zzz');
    expect(within(popup).getByText('No matches')).toBeInTheDocument();
    await user.clear(within(popup).getByLabelText(/Search/));
    await user.click(within(popup).getByRole('button', { name: /Weekly groceries/ }));
    await waitFor(() => expect(screen.queryByRole('dialog', { name: /open expenses/ })).not.toBeInTheDocument());
    expect(rows().filter((r) => r.classList.contains('open'))).toHaveLength(1);
  });

  it('opens the other Views and shows their details', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    expect(screen.getByRole('button', { name: /By category/ })).toHaveTextContent('Food 63%');
    await user.click(screen.getByRole('button', { name: /By category/ }));
    expect(await screen.findByText('$150.00 · 63%')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Paid vs your split/ }));
    expect(await screen.findByText(/paid \$120\.00 · share \$80\.00 · goal 34%/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Receipts/ }));
    expect(await screen.findByText(/1 visit · \$120\.00 · avg \$120\.00/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Biggest expenses/ }));
    expect(screen.getByRole('button', { name: /Biggest expenses/ })).toHaveAttribute('aria-expanded', 'true');
  });

  it('Budget check lists goals that are over and on track', async () => {
    budgetsApi.getBudget.mockResolvedValue(ok({ goals: {
      food: { per_person: false, limit_amount: '100.00', total_limit_amount: '100.00', spent_since_effective_on: '115.00' },
      rent: { per_person: false, limit_amount: '500.00', total_limit_amount: '500.00', spent_since_effective_on: '300.00' },
    } }));
    await open();
    expect(await screen.findByText('Food: 15% over')).toBeInTheDocument();
    expect(screen.getByText('$115 spent against a $100 goal')).toBeInTheDocument();
    expect(screen.getByText('Rent on track')).toBeInTheDocument();
    expect(screen.getByText('$200 left')).toBeInTheDocument();
  });

  it('says there are no goals when none are set', async () => {
    await open();
    expect(await screen.findByText(/No goals set for/)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Set one on Budgets' })).toHaveAttribute('href', '/budgets');
  });

  it('shows the empty state for a range with no expenses', async () => {
    analysisApi.getGroupAnalysis.mockResolvedValue(ok(analysis({ expense_count: 0, total: '0.00', category_totals: {}, months: [], member_metrics: [], store_metrics: [] })));
    expensesApi.getGroupExpenses.mockResolvedValue(ok([]));
    await open();
    expect(await screen.findByRole('heading', { name: 'No expenses in this range' })).toBeInTheDocument();
    expect(screen.getByText('No expenses in this range.')).toBeInTheDocument();
    expect(screen.getAllByRole('combobox', { name: /^Month or range/ }).length).toBeGreaterThan(0); // can still pick another month
  });

  it('checks the range before asking the server', async () => {
    await open('/report?from=2025-01&to=2026-06');
    expect(await screen.findByText(/at most 12 months/)).toBeInTheDocument();
    expect(analysisApi.getGroupAnalysis).not.toHaveBeenCalled();
  });

  it('changes group and month and asks again', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('$240.00');
    const [groupSelect] = screen.getAllByRole('combobox', { name: /^Group/ });
    await user.selectOptions(groupSelect, 'Quiet Group');
    await waitFor(() => expect(analysisApi.getGroupAnalysis).toHaveBeenLastCalledWith(6, month, month));
    // This group has expenses in one month only, so the month box offers just that month and no quick ranges.
    const [rangeSelect] = screen.getAllByRole('combobox', { name: /^Month or range/ });
    expect(Array.from(rangeSelect.options).map((o) => o.textContent)).toHaveLength(1);
  });

  it('"/" moves to the search box', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('Pizza night');
    await user.keyboard('/');
    expect(screen.getByLabelText('Search expenses')).toHaveFocus();
  });

  it('sends a 401 to the login page', async () => {
    analysisApi.getGroupAnalysis.mockResolvedValue(fail(401));
    render(<MemoryRouter initialEntries={['/report']}><App /></MemoryRouter>);
    expect(await screen.findByRole('heading', { name: /log in/i })).toBeInTheDocument();
  });

  it('says so when the report cannot be loaded, and Try again works', async () => {
    const user = userEvent.setup();
    analysisApi.getGroupAnalysis.mockResolvedValueOnce({ ok: false, status: 0, network: true });
    await open();
    expect(await screen.findByText(/couldn’t load the report/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'try again' }));
    expect(await screen.findByText('$240.00')).toBeInTheDocument();
  });

  it('is polite when you are not in that group', async () => {
    analysisApi.getGroupAnalysis.mockResolvedValue(fail(403));
    await open();
    expect(await screen.findByText(/not a member of this group/)).toBeInTheDocument();
  });

  it('has no accessibility violations (closed and with a row open)', async () => {
    const user = userEvent.setup();
    await open();
    await screen.findByText('$240.00');
    expect(await checkA11y()).toHaveNoViolations();
    await user.click(screen.getByRole('button', { name: 'Details for Taxi' }));
    expect(await checkA11y()).toHaveNoViolations();
  });
});
