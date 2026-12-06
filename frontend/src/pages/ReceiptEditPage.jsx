// Edit a saved scanned expense (Dec 6 rule: the person who made it, or a group admin).
// It opens the confirmed receipt (GET /receipts/{id}/confirmed), shows the same screen as the first review, and saves
// everything together (PUT /receipts/{id}/confirmed). The normal expense form can't be used here: the server refuses
// it for an expense that came from a receipt (409), because the items and the receipt total have to change with it.
import { useCallback, useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import '../receipt.css';
import '../sprint7.css';
import Message from '../components/Message.jsx';
import { useAuth } from '../components/RequireAuth.jsx';
import ReceiptReview from '../components/receipt/ReceiptReview.jsx';
import { getGroupExpenses } from '../api/expenses.js';
import { getGroupEvents } from '../api/groups.js';
import { getConfirmedReceipt, getReceipt, saveConfirmedReceipt } from '../api/receipts.js';
import { useGroupMembers, useKnownGroup } from '../lib/groupHooks.js';
import { formatMoney } from '../lib/splits.js';
import { usePageTitle } from '../lib/usePageTitle.js';

function Frame({ children }) {
  return (
    <main className="page-wrap rcpt s7">
      <div className="rc-top"><h1>Edit receipt expense</h1></div>
      {children}
    </main>
  );
}

export default function ReceiptEditPage() {
  usePageTitle('Edit receipt expense');
  const { receiptId } = useParams();
  const { onExpired } = useAuth();
  const [load, setLoad] = useState({ state: 'loading' }); // 'loading' | 'ready' | 'denied' | 'unsaved' | 'missing' | 'error'
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoad({ state: 'loading' });
    Promise.all([getConfirmedReceipt(receiptId), getReceipt(receiptId)]).then(([confirmed, receipt]) => {
      if (cancelled) return;
      if (confirmed.status === 401 || receipt.status === 401) return onExpired();
      if (confirmed.status === 403) return setLoad({ state: 'denied' });
      if (confirmed.status === 409) return setLoad({ state: 'unsaved' });
      if (confirmed.status === 404) return setLoad({ state: 'missing' });
      if (!confirmed.ok || !confirmed.data) return setLoad({ state: 'error' });
      setLoad({ state: 'ready', confirmed: confirmed.data, receipt: receipt.ok ? receipt.data : null });
    });
    return () => {
      cancelled = true;
    };
  }, [receiptId, attempt, onExpired]);

  if (load.state === 'loading') return <Frame><p className="mute" role="status">Loading the receipt…</p></Frame>;
  if (load.state === 'error') {
    return (
      <Frame>
        <div className="d-flex flex-column align-items-start gap-3">
          <Message kind="error" alert>We couldn’t load this receipt. Check your connection and try again.</Message>
          <button type="button" className="btn btn-ghost" onClick={() => setAttempt((n) => n + 1)}>Try again</button>
        </div>
      </Frame>
    );
  }
  if (load.state === 'denied') {
    return (
      <Frame>
        <Message kind="error" alert>Only the person who added this expense or a group admin can change it.</Message>
        <div><Link className="btn btn-ghost" to="/home">Back to Home</Link></div>
      </Frame>
    );
  }
  if (load.state === 'unsaved') {
    return (
      <Frame>
        <Message kind="error" alert>This receipt isn’t saved as an expense, so there is nothing to edit yet.</Message>
        <div><Link className="btn btn-tint" to={`/receipts/${receiptId}/review`}>Check the items</Link></div>
      </Frame>
    );
  }
  if (load.state === 'missing') {
    return (
      <Frame>
        <Message kind="error" alert>We couldn’t open this receipt. It may not exist, or it may belong to someone else.</Message>
        <div><Link className="btn btn-ghost" to="/home">Back to Home</Link></div>
      </Frame>
    );
  }
  return <ReadyEdit confirmed={load.confirmed} receipt={load.receipt} receiptId={receiptId} />;
}

function ReadyEdit({ confirmed, receipt, receiptId }) {
  const { profile, onExpired } = useAuth();
  const navigate = useNavigate();
  const { state: routeState } = useLocation();
  const returnTo = routeState?.returnTo ?? null; // where Cancel and Save go back to when the edit started on Balances
  const { status, members, reload } = useGroupMembers(confirmed.group_id);
  const group = useKnownGroup(confirmed.group_id) ?? { id: confirmed.group_id, name: 'Group', type: '' };
  const [events, setEvents] = useState([]);
  // Leftover cents go to whoever made the expense (the server uses expense.created_by when it saves an edit).
  const [creatorId, setCreatorId] = useState(routeState?.expense?.created_by ?? null);
  const [creatorKnown, setCreatorKnown] = useState(routeState?.expense?.created_by != null);

  useEffect(() => {
    let cancelled = false;
    getGroupEvents(confirmed.group_id)?.then?.((res) => {
      if (!cancelled && res?.ok && Array.isArray(res.data)) setEvents(res.data);
    });
    return () => {
      cancelled = true;
    };
  }, [confirmed.group_id]);

  useEffect(() => {
    if (creatorKnown) return undefined;
    let cancelled = false;
    getGroupExpenses(confirmed.group_id).then((res) => {
      if (cancelled) return;
      const found = res.ok && Array.isArray(res.data) ? res.data.find((e) => e.id === confirmed.expense_id) : null;
      setCreatorId(found?.created_by ?? profile.id);
      setCreatorKnown(true);
    });
    return () => {
      cancelled = true;
    };
  }, [creatorKnown, confirmed.group_id, confirmed.expense_id, profile.id]);

  const saveExpense = useCallback((body) => saveConfirmedReceipt(receiptId, body), [receiptId]);
  // The picture, status and date come from the plain receipt; the saved amounts and items come from the confirmed payload.
  const base = receipt ?? { id: Number(receiptId), group_id: confirmed.group_id, status: 'confirmed', uploader: null, receipt_date: null, items: [] };

  return (
    <Frame>
      {status === 'loading' && <p className="mute" role="status">Loading the group’s members…</p>}
      {status === 'error' && (
        <div className="d-flex flex-column align-items-start gap-3">
          <Message kind="error" alert>We couldn’t load the members. Check your connection and try again.</Message>
          <button type="button" className="btn btn-ghost" onClick={reload}>Try again</button>
        </div>
      )}
      {status === 'denied' && <Message kind="error" alert>You can’t edit expenses in this group.</Message>}
      {status === 'ready' && !creatorKnown && <p className="mute" role="status">Loading the expense…</p>}
      {status === 'ready' && creatorKnown && (
        <ReceiptReview
          receipt={{ ...base, store: confirmed.store, store_location: confirmed.store_location }}
          confirmed={confirmed}
          members={members}
          events={events}
          myId={profile.id}
          creatorId={creatorId}
          cancelTo={returnTo}
          groupName={group.name}
          saveItems={async () => ({ ok: true, status: 200, data: { items: [] } })}
          saveExpense={saveExpense}
          onExpired={onExpired}
          onSaved={({ description, cents }) =>
            returnTo ? navigate(returnTo) : navigate(`/groups/${confirmed.group_id}`, {
              state: { group, notices: [{ kind: 'ok', text: `Expense “${description}” updated: ${formatMoney(cents)}.` }] },
            })
          }
        />
      )}
    </Frame>
  );
}
