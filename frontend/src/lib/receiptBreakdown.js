// The numbers under the items of a receipt: Items subtotal, "Tax, tip & fees", Discount and the Receipt total.
// The reader fills in tax, tip, fees, discount and total; the server clears the total whenever the items are edited
// (it will not keep a stale printed total), so when there is no total this works it out from the parts.
import { formatCents } from './money.js';
import { toCents } from './splits.js';

const centsOr = (value, fallback = null) => {
  const c = toCents(value);
  return c === null ? fallback : c;
};

// The cents of every item the server saved, added up (what the reader found, before any edit on this screen).
export const itemsCents = (items) => (items ?? []).reduce((sum, item) => sum + (centsOr(item.line_total, 0)), 0);

// receipt    what GET /receipts/{id} returns (subtotal, tax, tip, fees, discount, total, items)
// itemsNow   the items on screen added up, in cents (they change while you edit)
// Returns { itemsCents, taxTipFeesCents, discountCents, totalCents, hasExtras }
//   chargesCents = the total minus the items as the receipt was read. When a printed total is there it is trusted
//   (so a charge the reader could not name still counts); otherwise tax + tip + fees - discount. The charges stay the
//   same while you edit prices, so the total moves with the items.
export function receiptBreakdown(receipt, itemsNow) {
  const atLoad = itemsCents(receipt?.items);
  const tax = centsOr(receipt?.tax, 0);
  const tip = centsOr(receipt?.tip, 0);
  const fees = centsOr(receipt?.fees, 0);
  const discount = Math.abs(centsOr(receipt?.discount ?? receipt?.discounts, 0));
  const printedTotal = centsOr(receipt?.total);
  const charges = printedTotal !== null && atLoad > 0 ? printedTotal - atLoad : tax + tip + fees - discount;
  const totalCents = itemsNow + charges;
  return {
    itemsCents: itemsNow,
    taxTipFeesCents: charges + discount,
    discountCents: discount,
    totalCents,
    hasExtras: charges !== 0 || discount !== 0,
  };
}

// Rows for the mini receipt under the items: SUBTOTAL, TAX, TIP & FEES, DISCOUNT. Empty when there is nothing extra.
export function breakdownSlipRows(b) {
  if (!b.hasExtras) return [];
  const plain = (c) => formatCents(c).replace('$', '');
  const rows = [{ key: 'sub', label: 'SUBTOTAL', amount: plain(b.itemsCents) }];
  if (b.taxTipFeesCents !== 0) rows.push({ key: 'ttf', label: 'TAX, TIP & FEES', amount: plain(b.taxTipFeesCents) });
  if (b.discountCents !== 0) rows.push({ key: 'disc', label: 'DISCOUNT', amount: `-${plain(b.discountCents)}` });
  return rows;
}
