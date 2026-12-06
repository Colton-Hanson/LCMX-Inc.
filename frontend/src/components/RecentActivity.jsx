import { Link } from 'react-router-dom';
import Avatar from './Avatar.jsx';
import { formatCents, toCents } from '../lib/money.js';
import { shortDay } from '../lib/reportView.js';

const SHOWN = 10; // no scrolling: the card grows to show this many, and the rest are counted at the bottom

// "Frank added Takeout", "You added Electric bill", "Maya marked a payment as paid". The persisted rows say who did it
// (actor_id); the older rows built from the ledger do not, so they show just what happened.
function describe(row, who) {
  const title = row.title || 'an expense';
  switch (row.event_type) {
    case 'expense_created':
    case 'receipt_confirmed':
      return { actor: who, verb: 'added', what: title };
    case 'expense_updated':
      return { actor: who, verb: 'changed', what: title };
    case 'expense_deleted':
      return { actor: who, verb: 'removed', what: title };
    case 'settlement_recorded':
      return { actor: who, verb: 'marked a payment as paid', what: '' };
    default:
      break;
  }
  if (row.kind === 'settlement') return { actor: '', verb: 'Payment', what: '' };
  if (row.kind === 'membership') return { actor: '', verb: title, what: '' };
  return { actor: '', verb: 'Expense', what: title };
}

// The "Recent activity" column on Home (from the mockup). The full list is on the Activity page.
export default function RecentActivity({ data, myId, myName }) {
  const rows = data.status === 'ready' ? data.activity.slice(0, SHOWN) : [];
  const more = data.status === 'ready' ? Math.max(0, data.activity.length - SHOWN) : 0;
  return (
    <aside className="panel home-activity" aria-labelledby="home-act-title">
      <div className="home-activity-in">
      <div className="panel-head">
        <h2 id="home-act-title">Recent activity</h2>
        <Link className="link-strong" to="/activity">See all</Link>
      </div>
      {data.status === 'loading' && <p className="text-body-secondary mb-0" role="status">Loading…</p>}
      {data.status === 'ready' && rows.length === 0 && <p className="text-body-secondary mb-0">Nothing here yet. Expenses and payments you are part of show up here.</p>}
      {rows.length > 0 && (
        <ul className="list-unstyled m-0 row-list" aria-label="Recent activity list">
          {rows.map((row) => {
            const who = row.actor_id == null ? '' : row.actor_id === myId ? 'You' : data.names[row.actor_id] ?? 'Someone';
            const text = describe(row, who);
            const amount = row.amount == null ? null : formatCents(toCents(row.amount) ?? 0);
            return (
              <li key={`${row.kind}-${row.activity_id ?? row.id}`}>
                <div className="row-item home-act-row">
                  {who === 'You' ? <Avatar text={myName} /> : who ? <Avatar text={who} /> : <Avatar text={row.group_name || '?'} single />}
                  <span className="row-grow">
                    <span className="home-act-line">
                      {text.actor && <span>{text.actor} </span>}
                      <span>{text.verb}</span>
                      {text.what && <b> {text.what}</b>}
                    </span>
                    <span className="row-sub">{row.group_name && <span className="home-act-group">{row.group_name}</span>}{row.group_name && ' · '}{shortDay(row.at)}</span>
                  </span>
                  {amount && <b className="home-act-amount">{amount}</b>}
                </div>
              </li>
            );
          })}
        </ul>
      )}
      {more > 0 && (
        // A second way to the full list, on the right at the bottom.
        <div className="home-act-foot">
          <Link className="home-act-more" to="/activity">{`+${more} more ${more === 1 ? 'entry' : 'entries'}`}</Link>
        </div>
      )}
      </div>
    </aside>
  );
}
