import { useEffect, useState } from 'react';
import Message from '../components/Message.jsx';
import { useAuth } from '../components/RequireAuth.jsx';
import { getActivity } from '../api/admin.js';
import { usePageTitle } from '../lib/usePageTitle.js';

const KIND = { expense: 'Expense', settlement: 'Payment', membership: 'Group' };

// Recent activity from the mockup heading. Membership rows (someone joined or left) have no amount, so no dollar sign is drawn for them.
export default function ActivityPage() {
  usePageTitle('Activity');
  const { onExpired } = useAuth();
  const [status, setStatus] = useState('loading');
  const [rows, setRows] = useState([]);

  useEffect(() => {
    let cancelled = false;
    getActivity().then((res) => {
      if (cancelled) return;
      if (res.status === 401) return onExpired();
      if (!res.ok || !Array.isArray(res.data)) return setStatus('error');
      setRows(res.data);
      setStatus('ready');
    });
    return () => {
      cancelled = true;
    };
  }, [onExpired]);

  return (
    <main className="page-wrap">
      <div>
        <h1>Activity</h1>
        <p className="text-body-secondary mt-1 mb-0">Expenses and payments that involve you.</p>
      </div>
      {status === 'loading' && <p className="text-body-secondary mb-0" role="status">Loading activity…</p>}
      {status === 'error' && (
        <Message kind="error" alert>We couldn’t load your activity. Check your connection and try again.</Message>
      )}
      {status === 'ready' && rows.length === 0 && (
        <section className="panel">
          <h2>Recent activity</h2>
          <p className="text-body-secondary mb-0">Nothing here yet. Expenses and payments you are part of show up here.</p>
        </section>
      )}
      {status === 'ready' && rows.length > 0 && (
        <section className="panel" aria-labelledby="act-title">
          <h2 id="act-title">Recent activity</h2>
          <ul className="list-unstyled m-0 row-list">
            {rows.map((row) => (
              <li key={`${row.kind}-${row.id}`}>
                <div className="row-item">
                  <span className="row-grow">
                    <span className="row-title">{row.title}</span>
                    <span className="text-body-secondary">{row.group_name} · {KIND[row.kind] ?? row.kind}</span>
                  </span>
                  {row.amount != null && <span>${row.amount}</span>}
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
