// Small helpers for the Monthly Report page. Months are "YYYY-MM" text; money stays in cents (never floats).

import { toCents } from './money.js';

export const MAX_RANGE_MONTHS = 12; // the server refuses longer ranges (422)

const MONTH_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

const MONTH_PATTERN = /^(\d{4})-(0[1-9]|1[0-2])$/;

// This month as "YYYY-MM" (the browser's own calendar month).
export function currentMonth(now = new Date()) {
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
}

// "2026-10" -> "October 2026". Anything else comes back unchanged.
export function monthLabel(month) {
  const match = MONTH_PATTERN.exec(String(month ?? ''));
  return match ? `${MONTH_NAMES[Number(match[2]) - 1]} ${match[1]}` : String(month ?? '');
}

// "Oct 2026" style for narrow table cells.
export const shortMonthLabel = (month) => {
  const label = monthLabel(month);
  return label === month ? label : `${label.split(' ')[0].slice(0, 3)} ${label.split(' ')[1]}`;
};

// "October 2026" for one month, "October 2026 to December 2026" for a range.
export const rangeLabel = (start, end) => (start === end ? monthLabel(start) : `${monthLabel(start)} to ${monthLabel(end)}`);

// How many months the range covers, counting both ends. null when either is not a valid month.
export function monthCount(start, end) {
  const a = MONTH_PATTERN.exec(String(start ?? ''));
  const b = MONTH_PATTERN.exec(String(end ?? ''));
  if (!a || !b) return null;
  return (Number(b[1]) - Number(a[1])) * 12 + Number(b[2]) - Number(a[2]) + 1;
}

// Checks a range before asking the server. Returns plain-language text for the first problem, or '' when it is fine.
export function validateRange(start, end) {
  if (!MONTH_PATTERN.test(String(start ?? ''))) return 'Pick a first month, like 2026-10.';
  if (!MONTH_PATTERN.test(String(end ?? ''))) return 'Pick a last month, like 2026-12.';
  const count = monthCount(start, end);
  if (count < 1) return 'The last month can’t be before the first month.';
  if (count > MAX_RANGE_MONTHS) return `A report can cover at most ${MAX_RANGE_MONTHS} months. Pick a shorter range.`;
  return '';
}

// The first and last day of the range as "YYYY-MM-DD" text, for filtering expenses by their ledger date.
export function rangeDates(start, end) {
  const [ey, em] = end.split('-').map(Number);
  const lastDay = new Date(Date.UTC(ey, em, 0)).getUTCDate();
  return { first: `${start}-01`, last: `${end}-${String(lastDay).padStart(2, '0')}` };
}

// The ledger date (UTC) of an expense, "YYYY-MM-DD". The server counts expenses by created_at in UTC, so the page does too.
export const ledgerDate = (createdAt) => String(createdAt ?? '').slice(0, 10);

// Keeps the expenses whose ledger date is inside the range.
export function expensesInRange(expenses, start, end) {
  const { first, last } = rangeDates(start, end);
  return (expenses ?? []).filter((e) => {
    const day = ledgerDate(e.created_at);
    return day >= first && day <= last;
  });
}

// Category rows for the chart, biggest first: [{ category, cents, percent }]. Percent is a whole number for the label.
export function categoryRows(categoryTotals) {
  const rows = Object.entries(categoryTotals ?? {}).map(([category, amount]) => ({ category, cents: toCents(amount) ?? 0 }));
  const total = rows.reduce((sum, r) => sum + r.cents, 0);
  return rows
    .sort((a, b) => b.cents - a.cents || a.category.localeCompare(b.category))
    .map((r) => ({ ...r, percent: total > 0 ? Math.round((r.cents * 100) / total) : 0 }));
}

// "groceries" -> "Groceries" (categories are stored lowercase).
export const categoryLabel = (category) => (category ? category.charAt(0).toUpperCase() + category.slice(1) : 'Uncategorized');

// "37.50" -> "37.5%"; null (no spending yet) -> "–". Percentages from the server are already in percentage points.
export function formatPercent(value) {
  if (value == null || value === '') return '–';
  const number = Number(value);
  return Number.isFinite(number) ? `${Number(number.toFixed(1))}%` : '–';
}
