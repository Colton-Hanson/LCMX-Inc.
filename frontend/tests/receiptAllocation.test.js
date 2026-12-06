// The review screen's math must match the server's (backend/app/services/receipt_amounts.py, allocate_receipt_amount).
// The expected numbers below were produced by running that Python function itself.
import { allocateReceiptAmount, splitItemEvenly } from '../src/lib/receiptAllocation.js';
import { breakdownSlipRows, itemsCents, receiptBreakdown } from '../src/lib/receiptBreakdown.js';
import { splitEvenly } from '../src/lib/receiptMath.js';

describe('allocateReceiptAmount mirrors the server', () => {
  it('gives the leftover cent to the creator first (tax and tip included)', () => {
    const base = { totalCents: 7783, itemSubtotalCents: 7140, itemShares: { 1: 3570, 2: 3570 } };
    expect(allocateReceiptAmount({ ...base, creatorId: 1 })).toMatchObject({ amount: 7783, shares: { 1: 3892, 2: 3891 }, leftoverIds: [1] });
    expect(allocateReceiptAmount({ ...base, creatorId: 2 })).toMatchObject({ amount: 7783, shares: { 1: 3891, 2: 3892 }, leftoverIds: [2] });
  });
  it('splits $10.00 over three people with the creator getting the extra cent', () => {
    const r = allocateReceiptAmount({ totalCents: 1000, itemSubtotalCents: 900, itemShares: { 1: 300, 2: 300, 3: 300 }, creatorId: 3 });
    expect(r.shares).toEqual({ 1: 333, 2: 333, 3: 334 });
  });
  it('only charges for the assigned items (a left-out item takes its part of the tax with it)', () => {
    const r = allocateReceiptAmount({ totalCents: 2640, itemSubtotalCents: 2400, itemShares: { 1: 1000, 2: 400 }, creatorId: 2 });
    expect(r).toMatchObject({ amount: 1540, shares: { 1: 1100, 2: 440 } });
  });
  it('when the creator is not in the split, leftover cents go by user id', () => {
    const r = allocateReceiptAmount({ totalCents: 10001, itemSubtotalCents: 9000, itemShares: { 5: 3000, 6: 3000 }, creatorId: 7 });
    expect(r).toMatchObject({ amount: 6667, shares: { 5: 3334, 6: 3333 } });
    const three = allocateReceiptAmount({ totalCents: 10001, itemSubtotalCents: 9000, itemShares: { 5: 3000, 6: 3000, 7: 3000 }, creatorId: 6 });
    expect(three.shares).toEqual({ 5: 3334, 6: 3334, 7: 3333 });
  });
  it('always adds up to the amount, and handles nothing assigned', () => {
    for (let total = 1000; total < 1100; total += 7) {
      const r = allocateReceiptAmount({ totalCents: total, itemSubtotalCents: 999, itemShares: { 1: 333, 2: 333, 3: 333 }, creatorId: 2 });
      expect(Object.values(r.shares).reduce((a, b) => a + b, 0)).toBe(r.amount);
    }
    expect(allocateReceiptAmount({ totalCents: 500, itemSubtotalCents: 500, itemShares: {}, creatorId: 1 })).toEqual({ amount: 0, shares: {}, leftoverIds: [] });
  });
  it('is exact for very large receipts', () => {
    const r = allocateReceiptAmount({ totalCents: 9999999999, itemSubtotalCents: 9999999998, itemShares: { 1: 4999999999, 2: 4999999999 }, creatorId: 1 });
    expect(Object.values(r.shares).reduce((a, b) => a + b, 0)).toBe(r.amount);
  });
});

describe('even splits of one item give leftover cents to the creator first', () => {
  it('moves the creator to the front', () => {
    expect(splitItemEvenly(100, [1, 2, 3], 3)).toEqual({ 3: 34, 1: 33, 2: 33 });
    expect(splitEvenly(100, [1, 2, 3], 2)).toEqual({ 1: 33, 2: 34, 3: 33 });
    expect(splitEvenly(100, [1, 2, 3])).toEqual({ 1: 34, 2: 33, 3: 33 }); // no creator: first in the list, as before
    expect(splitEvenly(100, [1, 2, 3], 9)).toEqual({ 1: 34, 2: 33, 3: 33 }); // creator not on the item
  });
});

describe('receiptBreakdown', () => {
  const read = { tax: '6.43', total: '77.83', items: [{ line_total: '71.40' }] };
  it('uses the printed total and shows the tax, tip and fees as the difference', () => {
    const b = receiptBreakdown(read, 7140);
    expect(b).toMatchObject({ itemsCents: 7140, taxTipFeesCents: 643, discountCents: 0, totalCents: 7783, hasExtras: true });
    expect(breakdownSlipRows(b).map((r) => r.label)).toEqual(['SUBTOTAL', 'TAX, TIP & FEES']);
  });
  it('builds the total from the parts when the server cleared it after an item edit', () => {
    const b = receiptBreakdown({ tax: '1.00', tip: '2.00', fees: '0.50', discount: '0.50', total: null, items: [{ line_total: '10.00' }] }, 1000);
    expect(b).toMatchObject({ taxTipFeesCents: 350, discountCents: 50, totalCents: 1300 });
    expect(breakdownSlipRows(b).map((r) => r.amount)).toEqual(['10.00', '3.50', '-0.50']);
  });
  it('moves the total with the items you edit, keeping the same charges', () => {
    expect(receiptBreakdown(read, 8140).totalCents).toBe(8783);
  });
  it('shows no extra rows on a receipt with no charges', () => {
    const b = receiptBreakdown({ total: '5.00', items: [{ line_total: '5.00' }] }, 500);
    expect(b).toMatchObject({ hasExtras: false, totalCents: 500 });
    expect(breakdownSlipRows(b)).toEqual([]);
    expect(itemsCents([{ line_total: '1.10' }, { line_total: '2.20' }])).toBe(330);
  });
});
