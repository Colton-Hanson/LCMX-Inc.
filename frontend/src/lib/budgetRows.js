// Turns a budget response into rows for the progress bars.
import { formatCents, toCents } from './money.js';

const cap = (text) => (text ? text.charAt(0).toUpperCase() + text.slice(1) : '');

// Each goal becomes { name, spent, goal, pct, over, status }. Per-person goals show your share.
export function budgetRows(budget, { perPerson = false, myId = null } = {}) {
  const goals = budget?.goals || {};
  return Object.entries(goals)
    .filter(([, g]) => Boolean(g.per_person) === perPerson)
    .map(([name, g]) => {
      const mine = perPerson ? g.member_progress?.[String(myId)] : null;
      const goal = toCents(perPerson ? g.limit_amount : g.total_limit_amount ?? g.limit_amount) ?? 0;
      const spent = toCents(mine ? mine.spent_since_effective_on : perPerson ? '0' : g.spent_since_effective_on) ?? 0;
      const over = spent > goal;
      const left = goal - spent;
      const pct = goal > 0 ? Math.round((spent / goal) * 100) : 0;
      let status = `${formatCents(left)} left`;
      if (over) status = `${formatCents(spent - goal)} over the goal`;
      else if (left === 0) status = 'At the goal';
      return { key: name, name: cap(name), spent, goal, pct, over, status, width: goal > 0 ? Math.min(100, (spent / goal) * 100) : 0 };
    })
    .sort((a, b) => a.name.localeCompare(b.name));
}

// First day the goal can count from: today in the current month, the 1st in a later month.
export function effectiveDay(month, today = new Date().toISOString().slice(0, 10)) {
  const first = `${month}-01`;
  return today.slice(0, 7) === month ? today : first;
}
