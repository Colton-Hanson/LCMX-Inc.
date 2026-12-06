// Receipt math in whole cents: line totals, lines for the mini receipt, and each person's share.
import { formatCents, toCents } from './splits.js';

// Quantity typed as a whole number from 1 up, or null.
export function toQuantity(text) {
  const value = String(text ?? '').trim();
  return /^\d{1,4}$/.test(value) && Number(value) >= 1 ? Number(value) : null;
}

// Quantity times price, or null when either can't be read.
export function lineCents(quantity, priceText) {
  const qty = toQuantity(quantity);
  const price = toCents(priceText);
  return qty === null || price === null ? null : qty * price;
}

// Splits one amount evenly. Leftover cents go one each to the first people in the list, so it always adds up. This is
// the server's rule for an automatic even split (backend split_calculator). Pass creatorId and, when that person is in
// the list, they go first: the server gives leftover cents to the person saving the receipt first
// (preferred_member_id), so the cents on this screen are the cents that get saved.
export function splitEvenly(cents, ids, creatorId) {
  if (ids.length === 0) return {};
  const order = creatorId != null && ids.includes(creatorId) ? [creatorId, ...ids.filter((id) => id !== creatorId)] : ids;
  const base = Math.floor(cents / order.length);
  const leftover = cents - base * order.length;
  return Object.fromEntries(order.map((id, index) => [id, base + (index < leftover ? 1 : 0)]));
}

// Everyone's total from the items. items: [{ cents, people: [id], shares? }], order: ids in display order.
// An item with shares ({ id: cents }, an edit of a saved receipt whose shares were not touched) keeps exactly those
// cents; any other item is split evenly between its people.
// Returns { shares: { id: cents }, assigned, leftOut, total }.
export function shareTotals(items, order, creatorId) {
  const shares = Object.fromEntries(order.map((id) => [id, 0]));
  let assigned = 0;
  let leftOut = 0;
  items.forEach((item) => {
    const cents = item.cents ?? 0;
    const people = order.filter((id) => item.people.includes(id));
    if (people.length === 0) {
      leftOut += cents;
      return;
    }
    assigned += cents;
    const parts = item.shares ?? splitEvenly(cents, people, creatorId);
    Object.entries(parts).forEach(([id, part]) => {
      if (id in shares) shares[id] += part;
    });
  });
  return { shares, assigned, leftOut, total: assigned + leftOut };
}

// Lines for the mini receipt: "PASTA  2 @ 2.19" and "4.38".
export function slipLines(items) {
  return items.map((item, index) => {
    const qty = Number(item.quantity) || 1;
    const name = String(item.name ?? '').trim().toUpperCase() || `ITEM ${index + 1}`;
    const unit = toCents(item.unit_price);
    const total = toCents(item.line_total) ?? (unit === null ? null : unit * qty);
    return {
      key: item.id ?? index,
      label: qty > 1 && unit !== null ? `${name}  ${qty} @ ${formatCents(unit)}` : name,
      amount: total === null ? '' : formatCents(total),
    };
  });
}

// "10/03/26" from "2026-10-03". Empty if it is not a date.
export function slipDate(isoDate) {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(isoDate ?? ''));
  return match ? `${match[2]}/${match[3]}/${match[1].slice(2)}` : '';
}

// Splits one amount between ids in proportion to weights ({ id: number }), in whole cents. Each person gets the rounded-down
// part; the leftover cents go one each to the creator first, then the others in order. Used for the Custom and Percentage
// splits of a scanned receipt (the weights are percentages or dollar amounts typed for each person).
export function splitByWeights(cents, ids, weights, creatorId) {
  const total = ids.reduce((sum, id) => sum + (weights[id] ?? 0), 0);
  if (ids.length === 0 || total <= 0) return splitEvenly(cents, ids, creatorId);
  const order = creatorId != null && ids.includes(creatorId) ? [creatorId, ...ids.filter((id) => id !== creatorId)] : ids;
  const parts = Object.fromEntries(order.map((id) => [id, Math.floor((cents * (weights[id] ?? 0)) / total)]));
  let left = cents - Object.values(parts).reduce((a, b) => a + b, 0);
  for (const id of order) {
    if (left <= 0) break;
    if ((weights[id] ?? 0) > 0) {
      parts[id] += 1;
      left -= 1;
    }
  }
  return parts;
}
