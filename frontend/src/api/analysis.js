// Backend call for the Monthly Report page. Same { ok, status, data?, network? } shape as the other API modules.
//
// Route used:
//   GET /groups/{id}/analysis?start_month=YYYY-MM[&end_month=YYYY-MM]
//
// The reply (all money as dollar strings, percentages as percentage points):
//   { group_id, start_month, end_month, start_date, end_date, expense_count, total,
//     category_totals: { category: "12.00" },
//     months: [{ month, total, category_totals }],
//     member_metrics: [{ user_id, name, paid_amount, share_amount, paid_percentage, share_percentage, configured_percentage }],
//     store_metrics: [{ store, visits, total, average_spend }] }
// A range with no expenses is NOT an error: it comes back with zeros and empty lists.
// 422 = the months were not valid (more than 12 months, end before start). 403 = not a member of the group.

import { API_PREFIX, request } from './http.js';

export const getGroupAnalysis = (groupId, startMonth, endMonth) => {
  const query = new URLSearchParams({ start_month: startMonth });
  if (endMonth && endMonth !== startMonth) query.set('end_month', endMonth);
  return request('GET', `${API_PREFIX}/groups/${groupId}/analysis?${query}`);
};
