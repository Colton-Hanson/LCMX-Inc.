// Backend calls for monthly budget goals. Goals never block an expense.
//   GET /groups/{id}/budgets/{YYYY-MM}        PUT .../goals/{category}  (group admins only)
//   GET /budgets/me/{YYYY-MM}                 PUT .../goals/{category}
// PUT body: { limit_amount, effective_on, per_person }. Category is saved lowercase.
import { API_PREFIX, request } from './http.js';

const base = (groupId, month) =>
  groupId ? `${API_PREFIX}/groups/${groupId}/budgets/${month}` : `${API_PREFIX}/budgets/me/${month}`;

export const getBudget = (groupId, month) => request('GET', base(groupId, month));

export const saveGoal = (groupId, month, category, { limitAmount, effectiveOn, perPerson = false }) =>
  request('PUT', `${base(groupId, month)}/goals/${encodeURIComponent(category)}`, {
    limit_amount: limitAmount,
    effective_on: effectiveOn,
    per_person: Boolean(groupId) && Boolean(perPerson),
  });
