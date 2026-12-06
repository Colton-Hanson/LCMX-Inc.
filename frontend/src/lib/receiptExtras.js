// Builds the slip for a saved receipt: item lines, then subtotal, tax, tip, fees, discount and the total.
// If the server total is missing (it clears it after edits), the total is worked out from the parts.
import { formatCents, toCents } from './money.js';

const plain = (cents) => formatCents(cents).replace('$', '');

export function receiptSlip(receipt) {
  const items = Array.isArray(receipt?.items) ? receipt.items : [];
  const lines = items.map((it) => ({
    key: it.id ?? it.name,
    label: `${Number(it.quantity) > 1 ? `${it.quantity} x ` : ''}${String(it.name ?? '').toUpperCase()}`,
    amount: plain(toCents(it.line_total) ?? 0),
  }));
  const itemsCents = items.reduce((sum, it) => sum + (toCents(it.line_total) ?? 0), 0);
  const subtotal = toCents(receipt?.subtotal) ?? itemsCents;
  const parts = [
    ['TAX', toCents(receipt?.tax)],
    ['TIP', toCents(receipt?.tip)],
    ['FEES', toCents(receipt?.fees)],
    ['DISCOUNT', toCents(receipt?.discount) == null ? null : -Math.abs(toCents(receipt.discount))],
  ].filter(([, c]) => c != null && c !== 0);
  const extras = parts.length ? [{ key: 'sub', label: 'SUBTOTAL', amount: plain(subtotal) }] : [];
  parts.forEach(([label, c]) => extras.push({ key: label, label, amount: plain(c) }));
  const computed = subtotal + parts.reduce((sum, [, c]) => sum + c, 0);
  const totalCents = toCents(receipt?.total) ?? computed;
  return { lines, extras, totalCents, total: plain(totalCents) };
}
