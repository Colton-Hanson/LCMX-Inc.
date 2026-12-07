import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getBalances } from '../api/expenses.js';
import { buildBalances } from '../lib/balances.js';
import { labelsFor } from '../lib/people.js';
import { formatMoney } from '../lib/splits.js';
import Message from './Message.jsx';
import { useAuth } from './RequireAuth.jsx';

// This group's non-zero balances, largest first, from GET /balances. Small expenses stay in the list below.
// members are the group's accepted members, used only to name people. membersReady is false until that list has loaded.
export default function GroupOwes({ groupId, members, membersReady }) {
  const { profile, onExpired } = useAuth();
  const [status, setStatus] = useState('loading'); // 'loading' | 'ready' | 'error'
  const [rows, setRows] = useState([]);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!membersReady) return undefined;
    let cancelled = false;
    setStatus('loading');
    getBalances().then((res) => {
      if (cancelled) return;
      if (res?.status === 401) return onExpired();
      if (!res?.ok) return setStatus('error');
      const built = buildBalances({
        balances: res.data,
        emailsByGroup: { [groupId]: labelsFor(members) },
        myId: profile.id,
      });
      const inGroup = (row) => row.groupId === groupId;
      const mine = [
        ...built.owedToYou.filter(inGroup).map((row) => ({ ...row, owesYou: true })),
        ...built.youOwe.filter(inGroup).map((row) => ({ ...row, owesYou: false })),
      ].sort((a, b) => b.cents - a.cents || a.name.localeCompare(b.name));
      setRows(mine);
      setStatus('ready');
    });
    return () => {
      cancelled = true;
    };
  }, [groupId, members, membersReady, attempt, onExpired, profile.id]);

  return (
    <section className="panel" aria-labelledby="owes-title">
      <div className="panel-head">
        <h2 id="owes-title">Who owes whom</h2>
        <Link className="link-strong" to="/balances">Balances</Link>
      </div>
      {(status === 'loading' || !membersReady) && <p className="text-body-secondary mb-0" role="status">Loading who owes whom…</p>}
      {status === 'error' && membersReady && (
        <div className="d-flex flex-column align-items-start gap-3">
          <Message kind="error" alert>We couldn’t load who owes whom. Check your connection and try again.</Message>
          <button type="button" className="btn btn-ghost" onClick={() => setAttempt((n) => n + 1)}>Try again</button>
        </div>
      )}
      {status === 'ready' && rows.length === 0 && <p className="text-body-secondary mb-0">Nothing is owed in this group.</p>}
      {status === 'ready' && rows.length > 0 && (
        <ul className="list-unstyled m-0">
          {rows.map((row) => (
            <li key={row.key}>
              {row.owesYou ? `${row.name} owes you ${formatMoney(row.cents)}` : `You owe ${row.name} ${formatMoney(row.cents)}`}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
