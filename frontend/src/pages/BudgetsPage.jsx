import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import Message from '../components/Message.jsx';
import { useAuth } from '../components/RequireAuth.jsx';
import { getMyGroups } from '../api/groups.js';
import { getBudget, saveGoal } from '../api/budgets.js';
import { CATEGORY_PRESETS, validateCategory } from '../lib/expenseValidators.js';
import { budgetRows, effectiveDay } from '../lib/budgetRows.js';
import { formatCents, toCents } from '../lib/money.js';
import { currentMonth, isMonth, monthLabel, recentMonths } from '../lib/months.js';
import { usePageTitle } from '../lib/usePageTitle.js';
import '../budgets.css';

// Next month first, then this month and the 11 before it.
function monthChoices(thisMonth) {
  const [y, m] = thisMonth.split('-').map(Number);
  const next = m === 12 ? `${y + 1}-01` : `${y}-${String(m + 1).padStart(2, '0')}`;
  return [next, ...recentMonths(thisMonth, 12)];
}

// Monthly goals, personal or for one group. Goals are targets and never block a purchase.
export default function BudgetsPage() {
  usePageTitle('Budgets');
  const { profile, onExpired } = useAuth();
  const myId = profile?.id;
  const [params, setParams] = useSearchParams();
  const thisMonth = currentMonth();
  const month = isMonth(params.get('mo')) ? params.get('mo') : thisMonth;
  const view = params.get('g') || 'me';
  const groupId = view === 'me' ? null : Number(view) || null;

  const [groups, setGroups] = useState([]);
  const [scope, setScope] = useState('total');
  const [state, setState] = useState({ status: 'loading' });
  const [reload, setReload] = useState(0);

  const [cat, setCat] = useState(CATEGORY_PRESETS[0]);
  const [customName, setCustomName] = useState('');
  const [amount, setAmount] = useState('');
  const [errors, setErrors] = useState({});
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState(null);

  const group = groups.find((g) => g.id === groupId) || null;
  const isAdmin = Boolean(group?.members?.find((m) => m.id === myId)?.is_admin);
  const pastMonth = month < thisMonth;
  const canEdit = !pastMonth && (groupId ? isAdmin : true);

  useEffect(() => {
    let cancelled = false;
    getMyGroups().then((res) => {
      if (cancelled) return;
      if (res.status === 401) return onExpired();
      if (res.ok && Array.isArray(res.data)) setGroups(res.data);
    });
    return () => {
      cancelled = true;
    };
  }, [onExpired]);

  useEffect(() => {
    let cancelled = false;
    setState({ status: 'loading' });
    getBudget(groupId, month).then((res) => {
      if (cancelled) return;
      if (res.status === 401) return onExpired();
      if (!res.ok || !res.data) return setState({ status: 'error' });
      setState({ status: 'ready', budget: res.data });
    });
    return () => {
      cancelled = true;
    };
  }, [groupId, month, reload, onExpired]);

  function update(changes) {
    const next = new URLSearchParams(params);
    Object.entries(changes).forEach(([k, v]) => (v ? next.set(k, v) : next.delete(k)));
    setParams(next, { replace: true });
    setSaveMsg(null);
  }

  async function onSave(e) {
    e.preventDefault();
    const name = cat === 'Other' && customName.trim() ? customName.trim() : cat;
    const next = {};
    const catError = validateCategory(name);
    if (catError) next.name = catError;
    const cents = toCents(amount.replace(/[$,\s]/g, ''));
    if (cents === null || cents <= 0) next.amount = 'Enter a goal greater than $0.00, like 200 or 200.00.';
    setErrors(next);
    if (Object.keys(next).length) return;

    setSaving(true);
    setSaveMsg(null);
    const res = await saveGoal(groupId, month, name.toLowerCase(), {
      limitAmount: (cents / 100).toFixed(2),
      effectiveOn: effectiveDay(month),
      perPerson: groupId ? scope === 'person' : false,
    });
    setSaving(false);
    if (res.status === 401) return onExpired();
    if (!res.ok) {
      const detail = typeof res.data?.detail === 'string' ? res.data.detail : '';
      return setSaveMsg({ kind: 'error', text: detail || 'We couldn’t save that goal. Try again.' });
    }
    setAmount('');
    setCustomName('');
    setSaveMsg({ kind: 'ok', text: `Saved a ${formatCents(cents)} goal for ${name}.` });
    setReload((n) => n + 1);
  }

  const perPerson = Boolean(groupId) && scope === 'person';
  const rows = state.status === 'ready' ? budgetRows(state.budget, { perPerson, myId }) : [];
  const totalGoal = rows.reduce((a, r) => a + r.goal, 0);
  const totalSpent = rows.reduce((a, r) => a + r.spent, 0);

  let heading = 'Your goals this month';
  let subheading = 'Everything you spend, shared and personal.';
  if (group) {
    heading = perPerson ? `${group.name}: goals for each person` : `${group.name}: group goals`;
    subheading = perPerson
      ? 'Each goal is for one person. These bars show your share.'
      : 'Spending by the whole group against one shared goal.';
  }

  return (
    <main className="page-wrap bg-page">
      <div className="bg-head">
        <div>
          <h1>Budgets</h1>
          <p className="text-body-secondary mt-1 mb-0">Monthly goals for {monthLabel(month)}.</p>
        </div>
        <div className="bg-pickers">
          <div className="bg-field">
            <label className="form-label" htmlFor="bg-view">Show goals for</label>
            <select id="bg-view" className="form-select form-select-lg" value={view} onChange={(e) => update({ g: e.target.value === 'me' ? '' : e.target.value })}>
              <option value="me">Personal</option>
              {groups.map((g) => <option key={g.id} value={g.id}>{g.name}</option>)}
            </select>
          </div>
          <div className="bg-field">
            <label className="form-label" htmlFor="bg-month">Month</label>
            <select id="bg-month" className="form-select form-select-lg" value={month} onChange={(e) => update({ mo: e.target.value === thisMonth ? '' : e.target.value })}>
              {monthChoices(thisMonth).map((m) => <option key={m} value={m}>{monthLabel(m)}</option>)}
            </select>
          </div>
        </div>
      </div>

      <div className="bg-cols">
        <section className="card bg-card" aria-labelledby="bg-title">
          <div>
            <h2 id="bg-title">{heading}</h2>
            <p className="text-body-secondary small mt-1 mb-0">{subheading}</p>
          </div>

          {groupId && (
            <div className="seg" role="group" aria-label="Which goals to show">
              <button type="button" className={scope === 'total' ? 'is-on' : ''} aria-pressed={scope === 'total'} onClick={() => setScope('total')}>The group total</button>
              <button type="button" className={scope === 'person' ? 'is-on' : ''} aria-pressed={scope === 'person'} onClick={() => setScope('person')}>Each person</button>
            </div>
          )}

          {state.status === 'loading' && <p className="mb-0" role="status">Loading goals…</p>}
          {state.status === 'error' && <Message kind="error" alert>We couldn’t load these goals. Check your connection and try again.</Message>}
          {state.status === 'ready' && rows.length === 0 && (
            <p className="mb-0">No goals set for {monthLabel(month)} yet.{canEdit ? ' Add one with Set a goal.' : ''}</p>
          )}

          {rows.length > 0 && (
            <>
              <ul className="bg-rows">
                {rows.map((r) => (
                  <li key={r.key} className="bg-row">
                    <div className="bg-line">
                      <span className="bg-name">{r.name}</span>
                      <span className="bg-money">{formatCents(r.spent)} <span className="text-body-secondary">of {formatCents(r.goal)}</span></span>
                    </div>
                    <div className={`bg-bar${r.over ? ' over' : ''}`} role="img" aria-label={`${r.name}: ${formatCents(r.spent)} of ${formatCents(r.goal)}, ${r.pct} percent of the goal`}>
                      <i style={{ width: `${r.width.toFixed(1)}%` }} />
                    </div>
                    <div className="bg-line">
                      <span className={`bg-tag${r.over ? ' over' : ''}`}>
                        {r.over && (
                          <svg className="bg-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l10 18H2zM12 10v5M12 18v.01" /></svg>
                        )}
                        {r.status}
                      </span>
                      <span className="small text-body-secondary">{r.pct}% of the goal</span>
                    </div>
                  </li>
                ))}
              </ul>
              <div className="bg-line bg-total">
                <span className="fw-semibold">All categories</span>
                <span className="bg-money">{formatCents(totalSpent)} <span className="text-body-secondary">of {formatCents(totalGoal)}</span></span>
              </div>
            </>
          )}
        </section>

        <aside className="bg-side">
          <section className="card bg-card" aria-labelledby="bg-set">
            <h2 id="bg-set">Set a goal</h2>
            {pastMonth && <p className="mb-0">Goals for past months can’t be changed.</p>}
            {!pastMonth && groupId && !isAdmin && <p className="mb-0">Only a group admin can set this group’s goals.</p>}
            {canEdit && (
              <form className="bg-form" onSubmit={onSave} noValidate>
                <div className="bg-field">
                  <label className="form-label" htmlFor="bg-cat">Category</label>
                  <select id="bg-cat" className="form-select form-select-lg" value={cat} onChange={(e) => setCat(e.target.value)}>
                    {CATEGORY_PRESETS.map((c) => <option key={c}>{c}</option>)}
                  </select>
                </div>
                {cat === 'Other' && (
                  <div className="bg-field">
                    <label className="form-label" htmlFor="bg-name">Name (optional)</label>
                    <input id="bg-name" className="form-control form-control-lg" type="text" maxLength={30} placeholder="For example, Gifts"
                      value={customName} onChange={(e) => setCustomName(e.target.value)}
                      aria-invalid={errors.name ? 'true' : undefined} aria-describedby={errors.name ? 'bg-name-err' : undefined} />
                    {errors.name && <p id="bg-name-err" className="bg-err" role="alert">{errors.name}</p>}
                  </div>
                )}
                <div className="bg-field">
                  <label className="form-label" htmlFor="bg-goal">Monthly goal</label>
                  <input id="bg-goal" className="form-control form-control-lg" type="text" inputMode="decimal" placeholder="$200.00"
                    value={amount} onChange={(e) => setAmount(e.target.value)}
                    aria-invalid={errors.amount ? 'true' : undefined} aria-describedby={errors.amount ? 'bg-goal-err' : undefined} />
                  {errors.amount && <p id="bg-goal-err" className="bg-err" role="alert">{errors.amount}</p>}
                </div>
                {groupId && (
                  <fieldset className="bg-field">
                    <legend className="form-label">This goal applies to</legend>
                    <div className="seg" role="group" aria-label="Goal applies to">
                      <button type="button" className={scope === 'total' ? 'is-on' : ''} aria-pressed={scope === 'total'} onClick={() => setScope('total')}>The group total</button>
                      <button type="button" className={scope === 'person' ? 'is-on' : ''} aria-pressed={scope === 'person'} onClick={() => setScope('person')}>Each person</button>
                    </div>
                  </fieldset>
                )}
                <div>
                  <button className="btn btn-tint" type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save goal'}</button>
                </div>
              </form>
            )}
            {saveMsg && saveMsg.kind === 'error' && <Message kind="error" alert>{saveMsg.text}</Message>}
            {saveMsg && saveMsg.kind === 'ok' && <Message kind="ok" role="status">{saveMsg.text}</Message>}
          </section>
          <div className="bg-note">
            <svg className="bg-ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" /><path d="M12 11v5M12 7.5v.01" /></svg>
            <p className="mb-0">Goals are targets, not limits. The app tracks new expenses against each goal and shows when one is passed. It never blocks a purchase.</p>
          </div>
        </aside>
      </div>
    </main>
  );
}
