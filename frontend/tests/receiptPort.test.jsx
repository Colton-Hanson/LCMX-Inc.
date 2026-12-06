// Tests for the receipt port: tax, tip and fees on every receipt screen, the server's rounding on the review screen,
// category on confirm, editing a saved scanned expense (creator or admin), and a picture that is already gone.
// The API modules are mocked, so no backend is needed.

import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';
import * as api from '../src/api/auth.js';
import * as groupsApi from '../src/api/groups.js';
import * as expensesApi from '../src/api/expenses.js';
import * as receiptsApi from '../src/api/receipts.js';
import { buildEditItems } from '../src/components/receipt/ReceiptReview.jsx';
import { editTarget } from '../src/lib/expensePermissions.js';
import { checkA11y } from './a11y.js';
import { renderApp, me, ok, fail, mockGroups } from './helpers.jsx';

vi.mock('../src/api/auth.js');
vi.mock('../src/api/groups.js');
vi.mock('../src/api/expenses.js');
vi.mock('../src/api/receipts.js');
vi.mock('../src/api/proposed.js', async (original) => ({ ...(await original()), deleteReceiptPicture: vi.fn() }));

const group = { id: 5, name: 'Lake House', type: 'outing' };
const members = [
  { user_id: 1, email: 'sam@example.com', is_admin: true },
  { user_id: 2, email: 'maya@example.com', is_admin: false },
  { user_id: 3, email: 'devin@example.com', is_admin: false },
];
const item = (id, name, quantity, unit, position) => ({ id, name, quantity, unit_price: unit, line_total: ((quantity * Math.round(Number(unit) * 100)) / 100).toFixed(2), position });
// Milk 7.00 + Bread 4.25 + Gum 1.00 = 12.25 items; tax 1.00 and tip 2.00 make the receipt total 15.25.
const withExtras = {
  id: 9, group_id: 5, uploader: 1, expense_id: null, status: 'read', store: 'Corner Market', store_location: null, receipt_date: '2026-10-03',
  subtotal: '12.25', tax: '1.00', tip: '2.00', fees: null, discount: null, total: '15.25',
  items: [item(1, 'Milk', 2, '3.50', 0), item(2, 'Bread', 1, '4.25', 1), item(3, 'Gum', 1, '1.00', 2)],
};

beforeEach(() => {
  vi.resetAllMocks();
  localStorage.clear();
  mockGroups(groupsApi, [group]);
  api.getProfile.mockResolvedValue(ok(me));
  groupsApi.getPendingInvitations.mockResolvedValue(ok([]));
  groupsApi.getMembers.mockResolvedValue(ok(members));
  groupsApi.getGroupEvents.mockResolvedValue(ok([]));
  expensesApi.getGroupExpenses.mockResolvedValue(ok([]));
  receiptsApi.getReceipt.mockResolvedValue(ok(withExtras));
  receiptsApi.getReceiptPicture.mockResolvedValue({ ok: true, status: 200, blob: new Blob(['jpeg'], { type: 'image/jpeg' }) });
  receiptsApi.saveReceiptItems.mockImplementation((id, list) => Promise.resolve(ok({ receipt_id: id, items: list.map((it, i) => ({ ...it, id: it.id ?? 100 + i })) })));
  receiptsApi.confirmReceipt.mockResolvedValue(ok({ receipt_id: 9, expense_id: 30, status: 'confirmed', amount: '15.25', shares: { 1: '5.09', 2: '5.08', 3: '5.08' }, excluded_item_ids: [] }, 201));
});

describe('Status screen', () => {
  it('shows the items subtotal, tax tip and fees, and the real receipt total', async () => {
    renderApp('/receipts/9', { fileName: 'corner-market.jpg' });
    expect(await screen.findByText('The AI finished reading it', {}, { timeout: 8000 })).toBeInTheDocument(); // first test of the file: allow for a slow cold start
    const found = screen.getByLabelText('What the AI found');
    expect(found).toHaveTextContent('Items subtotal$12.25');
    expect(found).toHaveTextContent('Tax, tip & fees$3.00');
    expect(found).toHaveTextContent('Receipt total$15.25');
    const slip = screen.getByRole('group', { name: /Receipt: Corner Market/ });
    expect(within(slip).getByText('SUBTOTAL')).toBeInTheDocument();
    expect(within(slip).getByText('TAX, TIP & FEES')).toBeInTheDocument();
    expect(slip).toHaveTextContent('TOTAL15.25');
  });

  it('builds the total from the parts when the server cleared it, and shows a discount', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok({ ...withExtras, total: null, tax: '1.00', tip: null, discount: '0.50' }));
    renderApp('/receipts/9', { fileName: 'x.jpg' });
    const found = await screen.findByLabelText('What the AI found');
    expect(found).toHaveTextContent('Tax, tip & fees$1.00'); // the 1.00 tax; the discount has its own row
    expect(found).toHaveTextContent('Discount-$0.50');
    expect(found).toHaveTextContent('Receipt total$12.75');
  });

  it('shows no extra rows when the receipt has no charges', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok({ ...withExtras, tax: null, tip: null, total: null, subtotal: null }));
    renderApp('/receipts/9', { fileName: 'x.jpg' });
    const found = await screen.findByLabelText('What the AI found');
    expect(found).not.toHaveTextContent('Tax, tip & fees');
    expect(found).toHaveTextContent('Receipt total$12.25');
  });
});

async function openReview() {
  const user = userEvent.setup();
  renderApp('/receipts/9/review');
  await screen.findByRole('heading', { name: 'What the AI found', level: 2 });
  return user;
}

describe('Review screen', () => {
  it('shows the breakdown and each person’s share with the tax and tip included, adding up to the receipt total', async () => {
    await openReview();
    const amounts = screen.getByLabelText('Receipt amounts');
    expect(amounts).toHaveTextContent('Items subtotal$12.25');
    expect(amounts).toHaveTextContent('Tax, tip & fees$3.00');
    const shares = Array.from(document.querySelectorAll('.prow .rv-money')).map((el) => el.textContent.match(/\$[\d,.]+/)[0]);
    // Item cents (Sam first): 4.10, 4.08, 4.07. Scaled to 15.25 and rounded down: 5.10, 5.07, 5.06; the 2 leftover cents go to Sam, then Maya.
    expect(shares).toEqual(['$5.11', '$5.08', '$5.06']);
    expect(screen.getByText(/2 leftover cents added to Sam \(you\), Maya/)).toBeInTheDocument();
    expect(screen.getAllByText('Receipt total').length).toBeGreaterThan(0);
  });

  it('sends the total, subtotal, tax, tip and the chosen category when saving', async () => {
    const user = await openReview();
    await user.type(screen.getByLabelText('Category (optional)'), 'Groceries');
    await user.click(screen.getByRole('button', { name: 'Save expense' }));
    expect(receiptsApi.confirmReceipt).toHaveBeenCalledTimes(1);
    const body = receiptsApi.confirmReceipt.mock.calls[0][1];
    expect(body).toMatchObject({ paid_by: 1, description: 'Corner Market', category: 'Groceries', subtotal: '12.25', tax: '1.00', tip: '2.00', total: '15.25' });
    expect(body.assignments).toHaveLength(3);
    // The expense saved is what the server says: $15.25.
    expect(await screen.findByText(/Expense “Corner Market” saved: \$15\.25 shared by 3 people\./)).toBeInTheDocument();
  });

  it('checks the category before saving', async () => {
    const user = await openReview();
    await user.type(screen.getByLabelText('Category (optional)'), 'a/b');
    await user.click(screen.getByRole('button', { name: 'Save expense' }));
    expect(await screen.findByText(/letters, numbers, spaces/i)).toBeInTheDocument();
    expect(receiptsApi.confirmReceipt).not.toHaveBeenCalled();
  });

  it('moves the total with the prices you edit (the tax and tip stay the same)', async () => {
    const user = await openReview();
    const milk = screen.getByRole('group', { name: /^Item 1: Milk$/ });
    await user.clear(within(milk).getByLabelText('Price for Milk'));
    await user.type(within(milk).getByLabelText('Price for Milk'), '4.50');
    await user.tab();
    await waitFor(() => expect(screen.getAllByText('$17.25').length).toBeGreaterThan(0)); // items 9.00 + 4.25 + 1.00 = 14.25, plus 3.00 tax and tip
    await user.click(screen.getByRole('button', { name: 'Save expense' }));
    await waitFor(() => expect(receiptsApi.confirmReceipt).toHaveBeenCalled());
    expect(receiptsApi.confirmReceipt.mock.calls[0][1]).toMatchObject({ subtotal: '14.25', total: '17.25' });
  });

  it('has no accessibility violations', async () => {
    await openReview();
    expect(await checkA11y()).toHaveNoViolations();
  });
});

// ---- editing a saved scanned expense -------------------------------------------------------------------------------

const confirmed = {
  receipt_id: 9, expense_id: 30, group_id: 5, description: 'Corner Market', paid_by: 1, event_id: null, category: 'groceries',
  store: 'Corner Market', store_location: '1 Main St', subtotal: '12.25', tax: '1.00', tip: '2.00', fees: null, discount: null, total: '15.25',
  items: [
    { id: 1, name: 'Milk', quantity: 2, unit_price: '3.50', line_total: '7.00', shares: [{ user_id: 1, amount: '3.50' }, { user_id: 2, amount: '3.50' }] },
    { id: 2, name: 'Bread', quantity: 1, unit_price: '4.25', line_total: '4.25', shares: [{ user_id: 1, amount: '2.13' }, { user_id: 3, amount: '2.12' }] },
    { id: 3, name: 'Gum', quantity: 1, unit_price: '1.00', line_total: '1.00', shares: null },
  ],
};
const saved = { ...withExtras, status: 'confirmed', expense_id: 30 };

describe('Edit a saved receipt', () => {
  beforeEach(() => {
    receiptsApi.getConfirmedReceipt.mockResolvedValue(ok(confirmed));
    receiptsApi.getReceipt.mockResolvedValue(ok(saved));
    receiptsApi.saveConfirmedReceipt.mockResolvedValue(ok({ receipt_id: 9, expense_id: 30, status: 'confirmed', amount: '14.00', shares: {}, excluded_item_ids: [] }));
    expensesApi.getGroupExpenses.mockResolvedValue(ok([{ id: 30, group_id: 5, created_by: 2, description: 'Corner Market', amount: '15.25', paid_by: 1, shares: {}, receipt_id: 9 }]));
  });

  async function openEdit() {
    const user = userEvent.setup();
    renderApp('/receipts/9/edit');
    await screen.findByRole('heading', { name: 'What the AI found', level: 2 });
    return user;
  }

  it('Cancel goes back to Balances when the edit was started there', async () => {
    expensesApi.getBalances.mockResolvedValue(ok({ group_balances: [], overall_balances: [], total_net: '0.00' }));
    const user = userEvent.setup();
    renderApp('/receipts/9/edit', { returnTo: '/balances' });
    await screen.findByRole('heading', { name: 'What the AI found', level: 2 });
    expect(screen.getByRole('link', { name: 'Cancel' })).toHaveAttribute('href', '/balances');
    await user.click(screen.getByRole('link', { name: 'Cancel' }));
    expect(await screen.findByRole('heading', { name: 'Balances', level: 1 })).toBeInTheDocument();
  });

  it('opens the saved receipt with its items, who shares them, and the saved amounts', async () => {
    await openEdit();
    expect(screen.getByRole('heading', { name: 'Edit receipt expense', level: 1 })).toBeInTheDocument();
    expect(screen.getByLabelText('Expense name')).toHaveValue('Corner Market');
    expect(screen.getByLabelText('Category (optional)')).toHaveValue('groceries');
    expect(screen.getByRole('group', { name: /^Item 1: Milk$/ })).toBeInTheDocument();
    expect(screen.getByLabelText('Receipt amounts')).toHaveTextContent('Tax, tip & fees$3.00');
    expect(screen.getByRole('button', { name: 'Save changes' })).toBeEnabled();
    expect(receiptsApi.getConfirmedReceipt).toHaveBeenCalledWith('9');
  });

  it('keeps the saved shares of an item you did not touch, and sends the total with the rest', async () => {
    const user = await openEdit();
    const gum = screen.getByRole('group', { name: /^Item 3: Gum$/ });
    await user.click(within(gum).getByRole('button', { name: /Who is in on Gum/ }));
    const panel = screen.getByRole('group', { name: 'Who is in on Gum' });
    await user.click(within(panel).getByRole('button', { name: 'Devin' }));
    await user.click(within(panel).getByRole('button', { name: 'Done' }));
    await user.click(screen.getByRole('button', { name: 'Save changes' }));
    await waitFor(() => expect(receiptsApi.saveConfirmedReceipt).toHaveBeenCalledTimes(1));
    const [id, body] = receiptsApi.saveConfirmedReceipt.mock.calls[0];
    expect(id).toBe('9');
    expect(body).toMatchObject({ paid_by: 1, description: 'Corner Market', category: 'groceries', store: 'Corner Market', store_location: '1 Main St', subtotal: '12.25', total: '15.25', tax: '1.00', tip: '2.00' });
    expect(body.assignments).toBeUndefined();
    expect(body.items[0]).toEqual({ id: 1, name: 'Milk', quantity: 2, unit_price: '3.50', shares: [{ user_id: 1, amount: '3.50' }, { user_id: 2, amount: '3.50' }] }); // untouched
    expect(body.items[1].shares).toHaveLength(2);
    expect(body.items[2]).toEqual({ id: 3, name: 'Gum', quantity: 1, unit_price: '1.00', member_ids: [3] }); // newly assigned
    expect(await screen.findByText(/Expense “Corner Market” updated: \$14\.00\./)).toBeInTheDocument();
    expect(receiptsApi.saveReceiptItems).not.toHaveBeenCalled(); // no item-by-item autosave for a saved receipt
  });

  it('says who can edit when the server answers 403, and when the receipt is not saved yet (409)', async () => {
    receiptsApi.getConfirmedReceipt.mockResolvedValue(fail(403));
    renderApp('/receipts/9/edit');
    expect(await screen.findByText('Only the person who added this expense or a group admin can change it.')).toBeInTheDocument();
  });

  it('points to the review screen for a receipt that is not saved yet', async () => {
    receiptsApi.getConfirmedReceipt.mockResolvedValue(fail(409));
    renderApp('/receipts/9/edit');
    expect(await screen.findByText(/isn’t saved as an expense/)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Check the items' })).toHaveAttribute('href', '/receipts/9/review');
  });
});

describe('Edit helpers', () => {
  it('sends a scanned expense to the receipt editor and a typed one to the normal form', () => {
    const g = { id: 5, name: 'Lake House', type: 'outing' };
    expect(editTarget({ id: 30, group_id: 5, receipt_id: 9 }, g)[0]).toBe('/receipts/9/edit');
    expect(editTarget({ id: 31, group_id: 5, receipt_id: null }, g)[0]).toBe('/groups/5/expenses/new');
    expect(editTarget({ id: 31, group_id: 5, receipt_id: null }, g)[1].edit.id).toBe(31);
  });
  it('builds the items for the PUT: untouched keep their shares, left-out items carry no shares', () => {
    const rows = [
      { id: 1, name: ' Milk ', qty: '2', price: '3.50', cents: 700, in: [1, 2], touched: false, savedShares: [{ user_id: 1, amount: '3.50' }, { user_id: 2, amount: '3.50' }] },
      { id: null, name: 'New', qty: '1', price: '2.00', cents: 200, in: [2], touched: true, savedShares: null },
      { id: 3, name: 'Gum', qty: '1', price: '1.00', cents: 100, in: [], touched: false, savedShares: null },
    ];
    expect(buildEditItems(rows)).toEqual([
      { id: 1, name: 'Milk', quantity: 2, unit_price: '3.50', shares: [{ user_id: 1, amount: '3.50' }, { user_id: 2, amount: '3.50' }] },
      { name: 'New', quantity: 1, unit_price: '2.00', member_ids: [2] },
      { id: 3, name: 'Gum', quantity: 1, unit_price: '1.00' },
    ]);
  });
});

describe('Picture that is already gone', () => {
  it('shows Picture removed when the server answers 409 instead of 404', async () => {
    receiptsApi.getReceiptPicture.mockResolvedValue({ ok: false, status: 409, data: { detail: 'Receipt picture is not available.' } });
    renderApp('/receipts/9', { fileName: 'x.jpg' });
    expect(await screen.findByRole('img', { name: /Picture removed/ })).toBeInTheDocument();
  });
});

// ---- a receipt typed in by hand (no picture) -----------------------------------------------------------------------
describe('Receipt typed by hand', () => {
  const manual = { id: 12, group_id: 5, uploader: 1, expense_id: null, status: 'read', file_type: 'img', store: 'Corner Cafe', store_location: null, receipt_date: '2026-12-06', subtotal: null, tax: null, tip: null, fees: null, discount: null, total: null, items: [] };

  it('opens the review screen with no items and no picture, and lets you add an item', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok(manual));
    const user = userEvent.setup();
    renderApp('/receipts/12/review', { category: 'Food' });
    await screen.findByRole('heading', { name: 'The items on your receipt', level: 2 }, { timeout: 8000 });
    expect(screen.getByLabelText('Category (optional)')).toHaveValue('Food');
    expect(screen.getByText(/Add the first item/)).toBeInTheDocument();
    expect(screen.queryByText(/Picture removed/)).not.toBeInTheDocument();
    expect(receiptsApi.getReceiptPicture).not.toHaveBeenCalled();
    expect(screen.getByRole('button', { name: 'Save expense' })).toBeDisabled();
    await user.click(screen.getByRole('button', { name: 'Add item' }));
    const row = screen.getByRole('group', { name: /^Item 1:/ });
    await user.type(within(row).getByLabelText('Item name'), 'Latte');
    await user.type(within(row).getByLabelText(/^Price for/), '4.50');
    await user.tab();
    await waitFor(() => expect(receiptsApi.saveReceiptItems).toHaveBeenCalledWith(12, [expect.objectContaining({ name: 'Latte', quantity: 1, unit_price: '4.50' })]));
    await user.click(screen.getByRole('button', { name: 'Save expense' }));
    await waitFor(() => expect(receiptsApi.confirmReceipt).toHaveBeenCalled());
    expect(receiptsApi.confirmReceipt.mock.calls[0][0]).toBe(12);
    expect(receiptsApi.confirmReceipt.mock.calls[0][1]).toMatchObject({ category: 'Food', subtotal: '4.50', total: '4.50' });
  });

  it('a manual receipt with no items is not the "could not read" dead end', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok(manual));
    renderApp('/receipts/12/review');
    expect(await screen.findByRole('button', { name: 'Add item' }, { timeout: 8000 })).toBeInTheDocument();
    expect(screen.queryByText(/couldn’t read this receipt/)).not.toBeInTheDocument();
  });
});

describe('Receipt total warning', () => {
  it('does not warn when the items plus tax add up to the printed total (the River Family receipt)', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok({
      ...withExtras, subtotal: '133.76', tax: '6.02', tip: null, total: '139.78',
      items: [item(1, 'Boxe brief 3 pk', 1, '18.65', 0), item(2, 'Rain jacket', 1, '43.94', 1), item(3, 'Yoga legg', 1, '18.79', 2), item(4, 'Cott t-shir', 3, '17.46', 3)],
    }));
    renderApp('/receipts/9/review');
    await screen.findByRole('heading', { name: 'What the AI found', level: 2 }, { timeout: 8000 });
    expect(screen.getByLabelText('Receipt amounts')).toHaveTextContent('Items subtotal$133.76');
    expect(screen.queryByText(/Check the prices/)).not.toBeInTheDocument();
  });

  it('still warns when the printed total really does not match', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok({ ...withExtras, tax: '1.00', tip: '2.00', total: '99.00' }));
    renderApp('/receipts/9/review');
    expect(await screen.findByText(/plus tax, tip and fees add up to \$15\.25, but the receipt total says \$99\.00/, {}, { timeout: 8000 })).toBeInTheDocument();
  });
});

describe('Split of a scanned receipt: Even, Custom, Percentage', () => {
  it('splitByWeights shares an amount in proportion, to the cent, with leftovers to the creator first', async () => {
    const { splitByWeights } = await import('../src/lib/receiptMath.js');
    expect(splitByWeights(1000, [1, 2], { 1: 5000, 2: 5000 }, 1)).toEqual({ 1: 500, 2: 500 });
    expect(splitByWeights(1001, [1, 2], { 1: 5000, 2: 5000 }, 2)).toEqual({ 2: 501, 1: 500 });
    expect(splitByWeights(1000, [1, 2, 3], { 1: 5000, 2: 3000, 3: 2000 }, 1)).toEqual({ 1: 500, 2: 300, 3: 200 });
    const odd = splitByWeights(999, [1, 2, 3], { 1: 3333, 2: 3333, 3: 3334 }, 1);
    expect(Object.values(odd).reduce((a, b) => a + b, 0)).toBe(999);
    expect(splitByWeights(500, [1, 2], { 1: 0, 2: 0 }, 1)).toEqual({ 1: 250, 2: 250 }); // no weights: even
  });

  it('shows the three buttons under Everyone’s share, Even by default', async () => {
    const user = await openReview();
    const group = screen.getByRole('group', { name: 'How to split this receipt' });
    expect(within(group).getByRole('button', { name: 'Even' })).toHaveAttribute('aria-pressed', 'true');
    await user.click(within(group).getByRole('button', { name: 'Percentage' }));
    expect(within(group).getByRole('button', { name: 'Percentage' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByLabelText('Percent for Sam (you)')).toBeInTheDocument();
  });

  it('Percentage: saves the receipt split 50 / 30 / 20 and blocks saving when the percents do not add up', async () => {
    const user = await openReview();
    await user.click(screen.getByRole('button', { name: 'Percentage' }));
    const pct = (name) => screen.getByLabelText(`Percent for ${name}`);
    for (const [name, value] of [['Sam (you)', '50'], ['Maya', '30'], ['Devin', '15']]) {
      await user.clear(pct(name));
      await user.type(pct(name), value);
    }
    expect(await screen.findByText(/must add up to 100%\. They add up to 95%/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Save expense' })).toBeDisabled();
    await user.clear(pct('Devin'));
    await user.type(pct('Devin'), '20');
    expect(screen.getByRole('button', { name: 'Save expense' })).toBeEnabled();
    // 15.25 total: Sam 50% = 7.63 (+1 leftover), Maya 30% = 4.57 (+1), Devin 20% = 3.05
    const row = (name) => screen.getAllByText(name).map((el) => el.closest('.prow')).find(Boolean);
    expect(row('Sam (you)')).toHaveTextContent('$7.6');
    await user.click(screen.getByRole('button', { name: 'Save expense' }));
    await waitFor(() => expect(receiptsApi.confirmReceipt).toHaveBeenCalled());
    const { assignments } = receiptsApi.confirmReceipt.mock.calls[0][1];
    const byUser = {};
    assignments.forEach((a) => a.shares.forEach((s) => { byUser[s.user_id] = (byUser[s.user_id] ?? 0) + Math.round(Number(s.amount) * 100); }));
    expect(byUser[1]).toBe(613); // items 12.25: 50% of each item, leftover cents to Sam
    expect(byUser[1] + byUser[2] + byUser[3]).toBe(1225);
    expect(byUser[1] > byUser[2] && byUser[2] > byUser[3]).toBe(true);
  });

  it('Custom: starts from the current amounts and needs them to add up to what is split', async () => {
    const user = await openReview();
    await user.click(screen.getByRole('button', { name: 'Custom' }));
    expect(screen.getByLabelText('Amount for Sam (you)')).toHaveValue('5.11');
    await user.clear(screen.getByLabelText('Amount for Sam (you)'));
    await user.type(screen.getByLabelText('Amount for Sam (you)'), '9');
    expect(await screen.findByText(/must add up to \$15\.25\. They add up to \$19\.14/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Save expense' })).toBeDisabled();
  });
});

describe('Product codes on item names', () => {
  it('drops a long code before the name of a freshly read item, and keeps short numbers', async () => {
    receiptsApi.getReceipt.mockResolvedValue(ok({ ...withExtras, items: [item(1, '2457600 SUMMER DRES', 1, '23.49', 0), item(2, '7UP 12 PK', 1, '5.00', 1), item(3, '5330310', 1, '2.05', 2)] }));
    renderApp('/receipts/9/review');
    await screen.findByRole('heading', { name: 'What the AI found', level: 2 }, { timeout: 8000 });
    expect(screen.getByRole('group', { name: /^Item 1: SUMMER DRES$/ })).toBeInTheDocument();
    expect(screen.getByRole('group', { name: /^Item 2: 7UP 12 PK$/ })).toBeInTheDocument();
    expect(screen.getByRole('group', { name: /^Item 3: 5330310$/ })).toBeInTheDocument(); // a name that is only a number stays
  });

  it('hides "Left out (not assigned)" unless something is left out', async () => {
    renderApp('/receipts/9/review');
    await screen.findByRole('heading', { name: 'What the AI found', level: 2 }, { timeout: 8000 });
    expect(screen.getByLabelText('Receipt amounts')).toBeInTheDocument();
    expect(screen.queryByText('Left out (not assigned)')).not.toBeInTheDocument();
  });
});
