// Pure helpers for the Monthly Report screen (the page that follows the "Analysis" mockup).
// Money is whole cents everywhere in here, never floats. The page turns cents into text with formatCents.

import { toCents } from './money.js';
import { currentMonth, ledgerDate, monthLabel } from './report.js';

// Person colours from the mockup, in order. Everyone keeps the same colour on the whole page.
export const PERSON_COLORS = [
  '#6aa5ee', '#b48af0', '#e0b13a', '#ee7fa6', '#9aa6b1', '#5fd0a0', '#f0a45c', '#7fd6d2', '#ff8a80', '#a3b0ff', '#c9a0ff',
  '#8fd694', '#f2c777', '#7bb8f5', '#f08fb4', '#b5c0cb', '#6fdcc4', '#ffb07a', '#9bc7ff', '#ff9d9d', '#d4b2ff', '#a8e08a',
];
export const colorFor = (index) => PERSON_COLORS[((index % PERSON_COLORS.length) + PERSON_COLORS.length) % PERSON_COLORS.length];

const SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const WEEKDAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

// "2026-10-30T12:00:00Z" -> "Oct 30" (the ledger date, UTC, same as the server uses).
export function shortDay(createdAt) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(createdAt ?? ''));
  return m ? `${SHORT[Number(m[2]) - 1]} ${Number(m[3])}` : '';
}

// "2026-10-30..." -> "Fri, Oct 30" for the daily-total headers.
export function dayHeading(createdAt) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(createdAt ?? ''));
  if (!m) return '';
  const weekday = WEEKDAY[new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]))).getUTCDay()];
  return `${weekday}, ${SHORT[Number(m[2]) - 1]} ${Number(m[3])}`;
}

// ---- Month or range choices -------------------------------------------------------------------------------------

// A choice is "FROM..TO" ("2026-12..2026-12" for one month). The page keeps it in the address as ?from=&to=.
export const choiceValue = (from, to) => `${from}..${to}`;

function shiftMonth(month, delta) {
  const [y, m] = month.split('-').map(Number);
  const n = y * 12 + (m - 1) + delta;
  return `${Math.floor(n / 12)}-${String((n % 12) + 1).padStart(2, '0')}`;
}

// Single months (this month and the 23 before it), then three quick ranges. A range that came from the address
// and is not in the list is added so the select always shows what is on screen.
export function rangeChoices(from, to, now = new Date(), onlyMonths) {
  const thisMonth = currentMonth(now);
  const list = [];
  // onlyMonths (a list of "YYYY-MM") keeps just the months that have expenses in this group; leave it out for every month.
  const wanted = onlyMonths ? new Set(onlyMonths) : null;
  for (let i = 0; i < 24; i += 1) {
    const month = shiftMonth(thisMonth, -i);
    if (!wanted || wanted.has(month)) list.push({ value: choiceValue(month, month), label: monthLabel(month) });
  }
  // The quick ranges only make sense when there is more than one month to cover.
  if (!wanted || wanted.size > 1) {
    [3, 6, 12].forEach((count) => {
      list.push({ value: choiceValue(shiftMonth(thisMonth, -(count - 1)), thisMonth), label: `Last ${count} months` });
    });
  }
  // "All time" (at the bottom): from the first month that has expenses to the last one. The server allows at most 12
  // months, so a longer history is cut to its newest 12.
  if (wanted && wanted.size > 1) {
    const months = [...wanted].sort();
    const last = months[months.length - 1];
    let first = months[0];
    const [fy, fm] = first.split('-').map(Number);
    const [ly, lm] = last.split('-').map(Number);
    if ((ly - fy) * 12 + lm - fm + 1 > 12) first = shiftMonth(last, -11);
    const value = choiceValue(first, last);
    const at = list.findIndex((c) => c.value === value);
    if (at !== -1) list.splice(at, 1); // the same range under another name (for example "Last 3 months")
    list.push({ value, label: 'All time' });
  }
  if (!list.some((c) => c.value === choiceValue(from, to))) {
    list.unshift({ value: choiceValue(from, to), label: from === to ? monthLabel(from) : `${monthLabel(from)} to ${monthLabel(to)}` });
  }
  return list;
}

// ---- Split wheel ------------------------------------------------------------------------------------------------

const VIEW = 100; // the wheel is drawn on a 100 x 100 canvas and scaled by CSS
const CENTER = 50;
const RADIUS = 47;
const LABEL_RADIUS = RADIUS * 0.7;
const f1 = (n) => n.toFixed(2);

// One slice per person who has a share. people: [{ id, cents }]. Returns slices with an SVG path, the percent text
// and whether that text fits inside the slice (it never goes outside: the wheel has no leader lines).
export function wheelSlices(people) {
  const parts = people.filter((p) => p.cents > 0);
  const total = parts.reduce((sum, p) => sum + p.cents, 0);
  if (total <= 0) return [];
  // Whole percents when they add up to 100, otherwise one decimal (so the labels never lie).
  const wholeSum = parts.reduce((sum, p) => sum + Math.round((p.cents * 100) / total), 0);
  const decimals = wholeSum !== 100;
  const fontUnits = (9.5 * 100) / 104;
  const point = (angle) => [CENTER + RADIUS * Math.sin(angle), CENTER - RADIUS * Math.cos(angle)];
  let acc = 0;
  return parts.map((p, i) => {
    const a0 = (acc / total) * 2 * Math.PI;
    acc += p.cents;
    const a1 = (i === parts.length - 1 ? 1 : acc / total) * 2 * Math.PI;
    const percent = decimals ? Math.round((p.cents * 1000) / total) / 10 : Math.round((p.cents * 100) / total);
    const text = `${percent}%`;
    const sweep = a1 - a0;
    const textWidth = text.length * 0.6 * fontUnits + 2.5;
    const mid = (a0 + a1) / 2;
    const [x0, y0] = point(a0);
    const [x1, y1] = point(a1);
    const whole = parts.length === 1;
    return {
      ...p,
      percent,
      text,
      whole,
      fits: sweep >= Math.PI / 2 || textWidth <= 2 * LABEL_RADIUS * Math.sin(sweep / 2),
      labelX: CENTER + LABEL_RADIUS * Math.sin(mid),
      labelY: CENTER - LABEL_RADIUS * Math.cos(mid),
      fontUnits,
      d: whole ? '' : `M${CENTER} ${CENTER} L${f1(x0)} ${f1(y0)} A${RADIUS} ${RADIUS} 0 ${sweep > Math.PI ? 1 : 0} 1 ${f1(x1)} ${f1(y1)} Z`,
    };
  });
}
export const WHEEL = { VIEW, CENTER, RADIUS };

// ---- One expense, ready to draw ---------------------------------------------------------------------------------

// Everyone's share of an expense in cents: [{ id, cents }] in member order.
export function sharesOf(expense, memberOrder) {
  const entries = Object.entries(expense.shares ?? {}).map(([id, amount]) => ({ id: Number(id), cents: toCents(amount) ?? 0 }));
  const rank = (id) => {
    const at = memberOrder.indexOf(id);
    return at === -1 ? 999 : at;
  };
  return entries.sort((a, b) => rank(a.id) - rank(b.id) || a.id - b.id);
}

// "even" when every share is within one cent of the others.
export function isEvenSplit(shares) {
  if (shares.length < 2) return true;
  const cents = shares.map((s) => s.cents);
  return Math.max(...cents) - Math.min(...cents) <= 1;
}

// ---- Who owes what still (from GET /balances) -------------------------------------------------------------------

// One row per other member with what is still open between you and them in this group.
//   direction  'owes-you' (they owe you), 'you-owe' (you owe them) or 'settled'
//   cents      the open amount (always positive)
//   list       the expenses in the report where that debt comes from: [{ expense, cents }]
export function owesRows({ balances, groupId, members, myId, expenses }) {
  const mine = (balances?.group_balances ?? []).filter((b) => b.group_id === groupId);
  const byUser = new Map(mine.map((b) => [b.other_user_id, toCents(b.net_amount) ?? 0]));
  return members
    .filter((m) => m.id !== myId)
    .map((m) => {
      const net = byUser.get(m.id) ?? 0;
      const direction = net > 0 ? 'owes-you' : net < 0 ? 'you-owe' : 'settled';
      const list = [];
      expenses.forEach((e) => {
        const shares = e.shares ?? {};
        if (direction === 'owes-you' && e.paid_by === myId && shares[m.id] != null) list.push({ expense: e, cents: toCents(shares[m.id]) ?? 0 });
        if (direction === 'you-owe' && e.paid_by === m.id && shares[myId] != null) list.push({ expense: e, cents: toCents(shares[myId]) ?? 0 });
      });
      list.sort((a, b) => String(b.expense.created_at).localeCompare(String(a.expense.created_at)));
      return { member: m, direction, cents: Math.abs(net), list };
    })
    .sort((a, b) => b.cents - a.cents || a.member.name.localeCompare(b.member.name));
}

// ---- Names under "Owe X on this expense" ----

// How many columns the names get on a phone: 1 name = 1, 2 = 2 (a row of two is fine), 3 or 4 = 2 (so 2 x 2, never a
// lone row of three), 5 or 6 = 3 (3 x 2), 7 to 9 = 3 (3 x 3), more = 4.
export function nameColumns(count) {
  if (count <= 1) return 1;
  if (count <= 4) return 2;
  if (count <= 9) return 3;
  return 4;
}

// "Repeats monthly · next due Dec 31" for the original of a monthly bill, "Monthly copy" for a copy the backend made,
// and '' for any other expense. Uses repeats_monthly, next_due_date and recurrence_source_id from the expense list.
export function repeatText(expense) {
  if (expense?.recurrence_source_id != null) return 'Monthly copy';
  if (!expense?.repeats_monthly) return '';
  const next = shortDay(expense.next_due_date);
  return next ? `Repeats monthly · next due ${next}` : 'Repeats monthly';
}

// ---- Trends by week ---------------------------------------------------------------------------------------------

// Spending in the last 7 days of the report compared with the 7 days before. Returns null when there is nothing to
// compare. The "last day" is the newest expense in the report, so an old month still gets a trend.
export function weekTrend(expenses) {
  if (expenses.length === 0) return null;
  const day = (e) => Date.UTC(...ledgerDate(e.created_at).split('-').map((p, i) => (i === 1 ? Number(p) - 1 : Number(p))));
  const last = Math.max(...expenses.map(day));
  const DAY = 86400000;
  let recent = 0;
  let before = 0;
  expenses.forEach((e) => {
    const age = Math.floor((last - day(e)) / DAY);
    const cents = toCents(e.amount) ?? 0;
    if (age < 7) recent += cents;
    else if (age < 14) before += cents;
  });
  if (before === 0) return { recent, before, percent: null };
  return { recent, before, percent: Math.round(((recent - before) * 100) / before) };
}

// ---- Budget check -----------------------------------------------------------------------------------------------

// Splits budget rows (from budgetRows) into goals that are over and goals that are on track.
export function budgetCheck(rows) {
  const over = rows.filter((r) => r.over).map((r) => ({ ...r, overPercent: r.goal > 0 ? Math.round(((r.spent - r.goal) * 100) / r.goal) : 0 }));
  const ok = rows.filter((r) => !r.over);
  return { over, ok };
}
