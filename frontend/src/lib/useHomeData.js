import { useEffect, useState } from 'react';
import { getActivity } from '../api/admin.js';
import { getGroupAnalysis } from '../api/analysis.js';
import { getBalances } from '../api/expenses.js';
import { buildBalances } from './balances.js';
import { toCents } from './money.js';
import { personLabel } from './people.js';
import { currentMonth } from './report.js';

// Everything the top of Home needs, loaded once: the balance totals, this month's spending and the recent activity.
//   status  'loading' | 'ready' | 'error'
//   built   buildBalances() result (who owes you, who you owe, totals)
//   mine, total  your share and the groups' total for this month, in cents
//   names   { userId: short name } for everyone in your groups
//   activity  the newest first rows of GET /activity (an empty list if that call fails)
// A failure only hides these parts of Home; the rest of the page keeps working.
export function useHomeData(myId, onExpired, groupsState) {
  const [state, setState] = useState({ status: 'loading' });

  // The groups come from the page's own group list (useMyGroups), so Home asks the server for them only once.
  const groupsReady = groupsState.status === 'ready';
  const groupsFailed = groupsState.status === 'error';
  const rawGroups = groupsState.raw;

  useEffect(() => {
    if (groupsFailed) {
      setState({ status: 'error' });
      return undefined;
    }
    if (!groupsReady) return undefined;
    let cancelled = false;
    const month = currentMonth();
    Promise.all([getBalances(), getActivity()]).then(async ([balances, activity]) => {
      if (cancelled) return;
      if ([balances, activity].some((r) => r.status === 401)) return onExpired?.();
      if (!balances.ok) return setState({ status: 'error' });
      const groups = { ok: true, data: rawGroups ?? [] };

      const namesByGroup = {};
      const groupNames = {};
      const names = {};
      groups.data.forEach((g) => {
        groupNames[g.id] = g.name;
        namesByGroup[g.id] = {};
        (g.members ?? []).forEach((m) => {
          namesByGroup[g.id][m.id] = personLabel(m);
          names[m.id] = personLabel(m);
        });
      });
      const built = buildBalances({ balances: balances.data, emailsByGroup: namesByGroup, groupNames, myId });

      const reports = await Promise.all(groups.data.map((g) => getGroupAnalysis(g.id, month)));
      if (cancelled) return;
      let mine = 0;
      let total = 0;
      reports.forEach((r) => {
        if (!r.ok || !r.data) return;
        total += toCents(r.data.total) ?? 0;
        mine += toCents(r.data.member_metrics?.find((m) => m.user_id === myId)?.share_amount) ?? 0;
      });
      setState({ status: 'ready', built, mine, total, month, names, activity: activity.ok && Array.isArray(activity.data) ? activity.data : [] });
    });
    return () => {
      cancelled = true;
    };
  }, [myId, onExpired, groupsReady, groupsFailed, rawGroups]);

  return state;
}
