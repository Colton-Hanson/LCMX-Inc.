// Month helpers for the monthly report. Months are "YYYY-MM" strings.

const NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const MONTH_RE = /^\d{4}-(0[1-9]|1[0-2])$/;

export const isMonth = (value) => MONTH_RE.test(String(value ?? ''));

// "2026-11" -> "November 2026"
export function monthLabel(month) {
  if (!isMonth(month)) return '';
  const [y, m] = month.split('-');
  return `${NAMES[Number(m) - 1]} ${y}`;
}

export function currentMonth(now = new Date()) {
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
}

// Number of months from start to end, inclusive. 0 when end is before start.
export function monthSpan(start, end) {
  if (!isMonth(start) || !isMonth(end)) return 0;
  const [sy, sm] = start.split('-').map(Number);
  const [ey, em] = end.split('-').map(Number);
  return Math.max(0, (ey * 12 + em) - (sy * 12 + sm) + 1);
}

// The last `count` months ending at `end`, newest first.
export function recentMonths(end, count = 12) {
  const [y, m] = end.split('-').map(Number);
  const out = [];
  for (let i = 0; i < count; i += 1) {
    const n = y * 12 + (m - 1) - i;
    out.push(`${Math.floor(n / 12)}-${String((n % 12) + 1).padStart(2, '0')}`);
  }
  return out;
}

// Range check for the picker. Gives an error sentence, or '' when fine.
export function rangeError(start, end) {
  const span = monthSpan(start, end);
  if (span === 0) return 'The last month must be the same as or after the first month.';
  if (span > 12) return 'Pick a range of 12 months or fewer.';
  return '';
}
