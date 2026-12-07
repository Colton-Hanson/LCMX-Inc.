// One group: members, events with who shares them, and recent expenses.
// Edit and delete (SCRUM-135) show only when the server allows this person to change the expense.
import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import Avatar from '../components/Avatar.jsx';
import Logo from '../components/Logo.jsx';
import Message from '../components/Message.jsx';
import PersonName from '../components/PersonName.jsx';
import GroupOwes from '../components/GroupOwes.jsx';
import RecentExpenses from '../components/RecentExpenses.jsx';
import { useAuth } from '../components/RequireAuth.jsx';
import { getGroupEvents } from '../api/groups.js';
import { parseGroupId, useGroupMembers, useKnownGroup } from '../lib/groupHooks.js';
import { typeLabel } from '../lib/groupTypes.js';
import { labelsFor } from '../lib/people.js';
import { formatMoney, toCents } from '../lib/splits.js';
import { useOpenSet } from '../lib/useOpenSet.js';
import { usePageTitle } from '../lib/usePageTitle.js';

// "12.50" -> "$12.50"; anything else is shown as it came.
const money = (amount) => {
  const cents = toCents(amount);
  return cents === null ? String(amount) : formatMoney(cents);
};

// Shown when the address has no valid group id, or the user can't open the group.
function Unavailable({ children }) {
  return (
    <main className="page-wrap page-wrap--narrow">
      <Link className="back-link" to="/groups">← Groups</Link>
      <Message kind="error" alert>{children}</Message>
    </main>
  );
}

// The group's own page: who is in it, and where to go next (new event, group settings).
// Messages from the page that sent the user here (invites sent, an event created) arrive in the router state.
export default function GroupPage() {
  const groupId = parseGroupId(useParams().groupId);
  if (groupId === null) {
    return <Unavailable>That group address isn’t valid.</Unavailable>;
  }
  return <GroupDetails groupId={groupId} />;
}

function GroupDetails({ groupId }) {
  const { profile, onExpired } = useAuth();
  const { state, pathname } = useLocation();
  const navigate = useNavigate();
  const group = useKnownGroup(groupId);
  const { status, members, reload } = useGroupMembers(groupId);
  const labels = labelsFor(members);
  const title = group?.name ?? 'Group';
  usePageTitle(title);

  // Messages from the page that sent the user here show once. They are copied out of the router state, then the
  // state is cleared, so a refresh or coming back later doesn't show a stale "Invite sent" after it was accepted.
  const [notices] = useState(() => state?.notices ?? []);
  useEffect(() => {
    if (state?.notices) navigate(pathname, { replace: true, state: { group: state.group } });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // The group's events come from the server.
  const [eventsState, setEventsState] = useState({ status: 'loading', list: [] }); // status: 'loading' | 'ready' | 'error'
  const [eventsAttempt, setEventsAttempt] = useState(0);
  const eventRows = useOpenSet(); // which events have their "Split between N people" open
  const [groupExpenses, setGroupExpenses] = useState([]); // the group's expenses, handed up by the Recent expenses card
  useEffect(() => {
    let cancelled = false; // ignore the reply if the page was closed first
    getGroupEvents(groupId).then((res) => {
      if (cancelled) return;
      if (res.status === 401) return onExpired();
      if (!res.ok || !Array.isArray(res.data)) return setEventsState({ status: 'error', list: [] });
      setEventsState({ status: 'ready', list: res.data });
    });
    return () => {
      cancelled = true;
    };
  }, [groupId, eventsAttempt, onExpired]);
  const events = eventsState.list;

  if (status === 'denied') {
    return <Unavailable>You can’t open this group. It may not exist, or you may not be an accepted member.</Unavailable>;
  }

  return (
    <main className="page-wrap">
      <div>
        <Link className="back-link" to="/groups">← Groups</Link>
        <div className="d-flex flex-wrap align-items-end justify-content-between gap-3">
          <div className="d-flex flex-wrap align-items-center gap-3">
            <Avatar text={title} large single />
            <div>
              <h1>{title}</h1>
              <p className="text-body-secondary small mb-0">
                {group && <span className="pill me-2">{typeLabel(group.type)}</span>}
                {status === 'ready' && `${members.length} ${members.length === 1 ? 'member' : 'members'}`}
              </p>
            </div>
          </div>
          <div className="btn-row group-actions">
            <Link className="btn btn-tint" to={`/groups/${groupId}/expenses/new`} state={{ group }}>Add expense</Link>
            <Link className="btn btn-ghost" to={`/groups/${groupId}/events/new`} state={{ group }}>New event</Link>
            <Link className="btn btn-ghost" to={`/groups/${groupId}/settings`} state={{ group }}>Group settings</Link>
          </div>
        </div>
      </div>

      {notices.map((n) => (
        <Message key={n.text} kind={n.kind} alert={n.kind === 'error'}>{n.text}</Message>
      ))}

      <div className="d-flex flex-wrap gap-4 align-items-start">
        {/* Left column: the group's expenses, then its events. */}
        <div className="d-flex flex-column gap-4" style={{ flex: '1 1 480px', minWidth: 0 }}>
          <GroupOwes groupId={groupId} members={members} membersReady={status === 'ready'} />
          <RecentExpenses groupId={groupId} group={group} members={members} membersReady={status === 'ready'} onExpenses={setGroupExpenses} />

          <section className="panel" aria-labelledby="events-title">
            <div className="panel-head">
              <h2 id="events-title">Events</h2>
              <span className="panel-actions">
                <Link className="btn btn-ghost mini-btn" to={`/groups/${groupId}/events/new`} state={{ group }}>New event</Link>
                {eventsState.status === 'ready' && events.length > 0 && (
                  <button type="button" className="btn btn-ghost mini-btn" onClick={() => eventRows.toggleAll(events.map((ev) => ev.id))}>
                    {eventRows.allOpen(events.map((ev) => ev.id)) ? 'Collapse all' : 'Expand all'}
                  </button>
                )}
              </span>
            </div>
            <p className="text-body-secondary mb-0">
              An event is a smaller circle inside the group, for expenses only some members share.
            </p>
            {eventsState.status === 'loading' && <p className="text-body-secondary mt-3 mb-0" role="status">Loading events…</p>}
            {eventsState.status === 'error' && (
              <div className="d-flex flex-column align-items-start gap-3 mt-3">
                <Message kind="error" alert>We couldn’t load the events. Check your connection and try again.</Message>
                <button type="button" className="btn btn-ghost" onClick={() => setEventsAttempt((n) => n + 1)}>Try again</button>
              </div>
            )}
            {eventsState.status === 'ready' && events.length > 0 && (
              <ul className="list-unstyled m-0 mt-3">
                {events.map((ev) => {
                  const spent = groupExpenses.filter((e) => e.event_id === ev.id); // the expenses that belong to this event
                  // Who paid what in this event, by payer name. For each payer: their expenses, and what every other person owes
                  // them (the sum of that person's shares on the expenses this payer paid). All from the server's paid_by and shares.
                  const nameOf = (id) => labels[id] ?? 'Former member';
                  const byName = (x, y) => nameOf(x).localeCompare(nameOf(y));
                  const payerIds = [...new Set(spent.map((e) => e.paid_by))].sort(byName);
                  const payers = payerIds.map((id) => {
                    const theirs = spent.filter((e) => e.paid_by === id).sort((x, y) => x.description.localeCompare(y.description));
                    const owes = {};
                    theirs.forEach((e) => Object.entries(e.shares ?? {}).forEach(([uid, amount]) => {
                      if (Number(uid) !== id) owes[uid] = (owes[uid] ?? 0) + (toCents(amount) ?? 0);
                    }));
                    const owedBy = Object.keys(owes).map(Number).sort(byName).filter((uid) => owes[uid] > 0);
                    return { id, theirs, total: theirs.reduce((sum, e) => sum + (toCents(e.amount) ?? 0), 0), owedBy, owes };
                  });
                  const sharers = new Set(spent.flatMap((e) => Object.keys(e.shares ?? {}).map(Number)));
                  const names = payerIds.map(nameOf);
                  const payersText = names.length <= 2 ? names.join(' and ') : `${names[0]}, ${names[1]} and ${names.length - 2} ${names.length - 2 === 1 ? 'other' : 'others'}`;
                  return (
                    <li key={ev.id} className="row-item">
                      <Logo size={32} /> {/* the pie logo marks every event */}
                      <span className="row-grow">
                        <span className="row-title">{ev.name}</span>
                      </span>
                      {/* One caret per event: closed, who paid and how many split it; open, each payer in name order with
                          their expenses and who owes them what. */}
                      <details className="exp-split ev-details" open={eventRows.isOpen(ev.id)} onToggle={(e) => eventRows.setOpen(ev.id, e.currentTarget.open)}>
                        <summary>
                          <span className="ev-sum">
                            <span>{spent.length === 0 ? 'No expenses yet' : `${payersText} paid for the event`}</span>
                            <span className="ev-sum-sub">
                              {spent.length === 0
                                ? `${ev.member_ids.length} ${ev.member_ids.length === 1 ? 'person' : 'people'} in it`
                                : `${sharers.size} ${sharers.size === 1 ? 'person' : 'people'} split it · ${spent.length} ${spent.length === 1 ? 'expense' : 'expenses'}`}
                            </span>
                          </span>
                        </summary>
                        {spent.length > 0 && (
                          <ul className="ev-payers" aria-label={`Who paid in ${ev.name}`}>
                            {payers.map((pr) => (
                              <li key={pr.id}>
                                <div className="ev-payer-head"><b>{nameOf(pr.id)} paid</b><span>{formatMoney(pr.total)}</span></div>
                                <ul className="ev-exps" aria-label={`Expenses ${nameOf(pr.id)} paid in ${ev.name}`}>
                                  {pr.theirs.map((e) => (
                                    <li key={e.id}><span className="ev-exp-name">{e.description}</span><span className="ev-exp-amt">{money(e.amount)}</span></li>
                                  ))}
                                </ul>
                                {pr.owedBy.length > 0 && (
                                  <p className="ev-owes">Owed to {nameOf(pr.id)}: {pr.owedBy.map((uid) => `${nameOf(uid)} ${formatMoney(pr.owes[uid])}`).join(', ')}</p>
                                )}
                              </li>
                            ))}
                          </ul>
                        )}
                      </details>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>
        </div>

        <section className="panel" aria-labelledby="members-title" style={{ flex: '1 1 320px', minWidth: 0 }}>
          <h2 id="members-title">Members</h2>
          {status === 'loading' && <p className="text-body-secondary mb-0" role="status">Loading members…</p>}
          {status === 'error' && (
            <>
              <Message kind="error" alert>We couldn’t load the members. Check your connection and try again.</Message>
              <div>
                <button type="button" className="btn btn-ghost" onClick={reload}>Try again</button>
              </div>
            </>
          )}
          {status === 'ready' && (
            <ul className="list-unstyled m-0">
              {members.map((m) => (
                <li key={m.user_id} className="row-item">
                  <Avatar text={labels[m.user_id]} />
                  <span className="row-grow row-title">
                    <PersonName label={labels[m.user_id]} email={m.email} />
                    {m.user_id === profile.id && ' (you)'}
                  </span>
                  <span className={`pill${m.is_admin ? ' pill--primary' : ''}`}>{m.is_admin ? 'Admin' : 'Member'}</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </main>
  );
}
