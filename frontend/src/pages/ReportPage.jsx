import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import Dialog from '../components/Dialog.jsx';
import Message from '../components/Message.jsx';
import Collapse from '../components/report/Collapse.jsx';
import OwesPopup from '../components/report/OwesPopup.jsx';
import SplitWheel from '../components/report/SplitWheel.jsx';
import MiniReceipt from '../components/receipt/MiniReceipt.jsx';
import { useAuth } from '../components/RequireAuth.jsx';
import { getGroupAnalysis } from '../api/analysis.js';
import { getBudget } from '../api/budgets.js';
import { getBalances, getGroupExpenses } from '../api/expenses.js';
import { getMyGroups } from '../api/groups.js';
import { getReceipt } from '../api/receipts.js';
import { budgetRows } from '../lib/budgetRows.js';
import { formatCents, formatReceiptDate, toCents } from '../lib/money.js';
import { editTarget } from '../lib/expensePermissions.js';
import { receiptSlip } from '../lib/receiptExtras.js';
import { categoryLabel, categoryRows, currentMonth, expensesInRange, monthCount, monthLabel, validateRange } from '../lib/report.js';
import {
  budgetCheck, choiceValue, colorFor, dayHeading, isEvenSplit, nameColumns, owesRows, rangeChoices, shortDay, sharesOf, weekTrend,
} from '../lib/reportView.js';
import { usePageTitle } from '../lib/usePageTitle.js';
import '../report.css';

const cents = (text) => toCents(text) ?? 0;
const whole = (c) => `$${Math.round(c / 100).toLocaleString('en-US')}`; // "$267", like the mockup's tiles
const firstName = (name, email) => String(name || email || 'Member').trim().split(/[\s@]/)[0];
const RECEIPT_ICON = (
  <svg className="ri" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true" focusable="false">
    <path d="M6 3h12v18l-3-2-3 2-3-2-3 2z" /><path d="M9 8h6M9 12h6" />
  </svg>
);

// Monthly Report (SCRUM-151). This screen follows the "Analysis" page of the dark mockup: a left column of numbers and
// Views, and on the right the expense table with its search, filters and the who-paid bar. It is called "Monthly
// Report" here. Everything is read-only and comes from the backend:
//   GET /groups/{id}/analysis (totals, members, stores), GET /groups/{id}/expenses (the rows and their shares),
//   GET /balances (who owes what still), GET /groups/{id}/budgets/{month} (Budget check).
// Suggestions and Trends by week are worked out here from the expense list.
export default function ReportPage() {
  usePageTitle('Monthly Report');
  const { profile, onExpired } = useAuth();
  const myId = profile?.id;
  const [params, setParams] = useSearchParams();

  const thisMonth = useMemo(() => currentMonth(), []);
  const from = params.get('from') || thisMonth;
  const to = params.get('to') || from;
  const rangeProblem = validateRange(from, to);

  const [groups, setGroups] = useState(null); // null while loading
  const [groupsFailed, setGroupsFailed] = useState(false);
  const groupId = Number(params.get('group')) || groups?.[0]?.id || null;
  const group = groups?.find((g) => g.id === groupId) ?? null;
  const [attempt, setAttempt] = useState(0);
  const [data, setData] = useState({ status: 'idle' });

  useEffect(() => {
    let cancelled = false;
    getMyGroups().then((res) => {
      if (cancelled) return;
      if (res.status === 401) return onExpired();
      if (!res.ok || !Array.isArray(res.data)) return setGroupsFailed(true);
      setGroups(res.data);
    });
    return () => {
      cancelled = true;
    };
  }, [onExpired, attempt]);

  useEffect(() => {
    if (!groupId || rangeProblem) return undefined;
    let cancelled = false;
    setData({ status: 'loading' });
    Promise.all([
      getGroupAnalysis(groupId, from, to),
      getGroupExpenses(groupId),
      getBalances(),
      getBudget(groupId, to),
    ]).then(([analysis, list, balances, budget]) => {
      if (cancelled) return;
      if ([analysis, list, balances, budget].some((r) => r.status === 401)) return onExpired();
      if (analysis.status === 403 || analysis.status === 404) return setData({ status: 'denied' });
      if (analysis.status === 422) return setData({ status: 'invalid', detail: analysis.data?.detail });
      if (!analysis.ok || !analysis.data) return setData({ status: 'error' });
      setData({
        status: 'ready',
        analysis: analysis.data,
        expenses: list.ok && Array.isArray(list.data) ? list.data : [],
        listFailed: !list.ok,
        balances: balances.ok ? balances.data : null,
        budget: budget.ok ? budget.data : null,
      });
    });
    return () => {
      cancelled = true;
    };
  }, [groupId, from, to, rangeProblem, attempt, onExpired]);

  const update = (patch) => {
    const next = new URLSearchParams(params);
    Object.entries(patch).forEach(([key, value]) => (value ? next.set(key, value) : next.delete(key)));
    setParams(next, { replace: true });
  };
  // Only months that have expenses in this group are offered (while the group is loading, just the one on screen).
  const populated = data.status === 'ready' ? [...new Set(data.expenses.map((e) => String(e.created_at ?? '').slice(0, 7)).filter(Boolean))] : [];
  const choices = useMemo(() => rangeChoices(from, to, new Date(), populated), [from, to, populated.join(',')]); // eslint-disable-line react-hooks/exhaustive-deps
  const pickRange = (value) => {
    const [a, b] = value.split('..');
    update({ from: a, to: b });
  };

  const subtitle = group && !rangeProblem ? `${group.name} · ${from === to ? monthLabel(from) : `${monthLabel(from)} to ${monthLabel(to)}`}` : 'Spending by month';

  // The Group and Month or range boxes. They sit in the header of the right-hand box on a computer, and under the
  // title on a phone (the mockup does the same), so they are drawn twice and the stylesheet shows one set.
  const selects = (suffix) => (
    <>
      <label className="fsel" htmlFor={`rp-group-${suffix}`}>
        <small>Group</small>
        <select id={`rp-group-${suffix}`} value={groupId ?? ''} disabled={!groups?.length} onChange={(e) => update({ group: e.target.value })}>
          {(groups ?? []).map((g) => <option key={g.id} value={g.id}>{g.name}</option>)}
        </select>
        <i aria-hidden="true">&#9662;</i>
      </label>
      <label className={`fsel${rangeProblem ? ' bad' : ''}`} htmlFor={`rp-range-${suffix}`}>
        <small>Month or range</small>
        <select id={`rp-range-${suffix}`} value={choiceValue(from, to)} onChange={(e) => pickRange(e.target.value)} aria-invalid={rangeProblem ? 'true' : undefined}>
          {choices.map((c) => <option key={c.value} value={c.value}>{c.label}</option>)}
        </select>
        <i aria-hidden="true">&#9662;</i>
      </label>
    </>
  );

  return (
    <main className="rp-main">
      {groupsFailed && (
        <Message kind="error" alert>
          We couldn’t load your groups. <button type="button" className="btn btn-link p-0 align-baseline" onClick={() => { setGroupsFailed(false); setAttempt((n) => n + 1); }}>Try again</button>
        </Message>
      )}
      {groups && groups.length === 0 && (
        <section className="card rd-empty">
          <h1 className="pt">Monthly Expense Report</h1>
          <p>You aren’t in a group yet. The report fills in once your group has expenses.</p>
          <p><Link className="btn" to="/groups/new">Create a group</Link></p>
        </section>
      )}
      {groups && groups.length > 0 && (
        <ReportLayout
          title={<h1 className="pt">Monthly Expense Report</h1>}
          subtitle={subtitle}
          dd={<div className="dd">{selects('phone')}</div>}
          selects={selects('desk')}
          rangeProblem={rangeProblem}
          data={data}
          group={group}
          groups={groups}
          myId={myId}
          from={from}
          to={to}
          retry={() => setAttempt((n) => n + 1)}
        />
      )}
      {!groups && !groupsFailed && <p className="mute" role="status">Loading your groups…</p>}
    </main>
  );
}

// The two columns, with the loading, error and empty cases.
function ReportLayout({ title, subtitle, dd, selects, rangeProblem, data, group, groups, myId, from, to, retry }) {
  const status = rangeProblem ? 'range' : data.status;
  const titleCard = (
    <div className="card ttl">
      {title}
      <div className="sub">{subtitle}</div>
    </div>
  );

  if (status !== 'ready') {
    return (
      <div className="rd">
        <div className="l">
          {titleCard}
          {dd}
          <div className="card">
            {status === 'range' && <p className="error text-danger" role="alert">{rangeProblem}</p>}
            {status === 'loading' && <p className="mute" role="status">Loading the report…</p>}
            {status === 'denied' && <p className="text-danger" role="alert">You’re not a member of this group, so its report isn’t available.</p>}
            {status === 'invalid' && <p className="text-danger" role="alert">{typeof data.detail === 'string' ? data.detail : 'That range isn’t valid. Try different months.'}</p>}
            {status === 'error' && (
              <p className="text-danger" role="alert">
                We couldn’t load the report. Check your connection and <button type="button" className="btn btn-link p-0 align-baseline" onClick={retry}>try again</button>.
              </p>
            )}
            {status === 'idle' && <p className="mute" role="status">Loading…</p>}
          </div>
        </div>
        <div className="scrollbox">
          <div className="sh"><div className="srow">{selects}</div></div>
        </div>
      </div>
    );
  }
  return <ReportBody {...{ titleCard, dd, selects, data, group, groups, myId, from, to }} />;
}

function ReportBody({ titleCard, dd, selects, data, group, myId, from, to }) {
  const navigate = useNavigate();
  const { analysis, expenses: allExpenses, balances, budget, listFailed } = data;
  const expenses = useMemo(() => expensesInRange(allExpenses, from, to), [allExpenses, from, to]);

  // Members in a fixed order (by id) give everyone one colour for the whole page.
  const members = useMemo(() => {
    const fromGroup = (group?.members ?? []).map((m) => ({ id: m.id, name: firstName(m.name, m.email), email: m.email, isAdmin: m.is_admin }));
    const known = new Set(fromGroup.map((m) => m.id));
    analysis.member_metrics.forEach((m) => {
      if (!known.has(m.user_id)) fromGroup.push({ id: m.user_id, name: firstName(m.name), email: '', isAdmin: false });
    });
    return fromGroup.sort((a, b) => a.id - b.id);
  }, [group, analysis]);
  const order = members.map((m) => m.id);
  const nameOf = useCallback((id) => members.find((m) => m.id === id)?.name ?? 'A member', [members]);
  const colorOf = useCallback((id) => colorFor(Math.max(0, order.indexOf(id))), [order]);

  const me = analysis.member_metrics.find((m) => m.user_id === myId);
  const totalCents = cents(analysis.total);
  const paidPct = me?.paid_percentage != null ? Math.round(Number(me.paid_percentage)) : 0;
  const splitPct = me?.share_percentage != null ? Math.round(Number(me.share_percentage)) : 0;
  // What you owe for the expenses in THIS report, worked out the same way the balance is built: for each other person,
  // your shares on what they paid minus their shares on what you paid. Only a person you come out owing counts.
  // (A person's expenses and yours cancel each other, which is why this is smaller than adding up the red shares.)
  const netToPerson = {};
  expenses.forEach((e) => {
    const mine = e.shares?.[myId];
    if (e.paid_by !== myId && mine != null) netToPerson[e.paid_by] = (netToPerson[e.paid_by] ?? 0) + cents(mine);
    if (e.paid_by === myId) {
      Object.entries(e.shares ?? {}).forEach(([id, amount]) => {
        if (Number(id) !== myId) netToPerson[id] = (netToPerson[id] ?? 0) - cents(amount);
      });
    }
  });
  const owedTo = new Set(Object.entries(netToPerson).filter(([, c]) => c > 0).map(([id]) => Number(id)));
  const youOweHere = Object.values(netToPerson).reduce((sum, c) => sum + Math.max(0, c), 0);
  // The running balance from GET /balances covers every month and already has your payments taken off.
  const youOwe = (balances?.group_balances ?? []).filter((b) => b.group_id === group.id).reduce((sum, b) => sum + cents(b.you_owe), 0);
  const biggest = expenses.reduce((top, e) => (cents(e.amount) > cents(top?.amount) || !top ? e : top), null);
  const cats = categoryRows(analysis.category_totals);
  const receiptCount = expenses.filter((e) => e.receipt_id != null).length;
  const trend = useMemo(() => weekTrend(expenses), [expenses]);
  const owes = useMemo(
    () => owesRows({ balances, groupId: group.id, members, myId, expenses }).map((r) => ({ ...r, color: colorOf(r.member.id) })),
    [balances, group.id, members, myId, expenses, colorOf]
  );
  const openPeople = owes.filter((r) => r.direction !== 'settled');
  const owedToYou = owes.filter((r) => r.direction === 'owes-you').reduce((s, r) => s + r.cents, 0);
  const label = from === to ? monthLabel(from) : `${monthLabel(from)} to ${monthLabel(to)}`;
  const empty = analysis.expense_count === 0;

  // ---- the table: search, chips, sort, daily totals, open rows ----
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [newest, setNewest] = useState(true);
  const [daily, setDaily] = useState(false);
  const [openRows, setOpenRows] = useState(() => new Set());
  const [flashId, setFlashId] = useState(null);
  const [slipId, setSlipId] = useState(null);
  const [views, setViews] = useState({});
  const [popup, setPopup] = useState(null); // { userId }
  const anchors = useRef({});
  const scrollRef = useRef(null);
  const boxRef = useRef(null);
  // On a computer the expense list is as tall as its rows, but never taller than the left column (down to the bottom of
  // Suggestions), and it scrolls inside after that. The left column's height is watched here and passed to the CSS.
  const [leftHeight, setLeftHeight] = useState(null);
  const watcher = useRef(null);
  const leftRef = useCallback((node) => {
    watcher.current?.disconnect();
    watcher.current = null;
    if (!node || typeof ResizeObserver === 'undefined') return;
    watcher.current = new ResizeObserver(() => setLeftHeight(Math.round(node.getBoundingClientRect().height)));
    watcher.current.observe(node);
  }, []);
  const searchRef = useRef(null);

  // "/" jumps to the search box, like the mockup.
  useEffect(() => {
    const onKey = (e) => {
      if (e.key !== '/' || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || e.target.isContentEditable) return;
      e.preventDefault();
      searchRef.current?.focus();
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  const matches = (e) => {
    if (filter === 'rc' && e.receipt_id == null) return false;
    if (filter === 'you' && e.paid_by !== myId) return false;
    if (filter === '100' && cents(e.amount) <= 10000) return false;
    const q = search.trim().toLowerCase();
    if (!q) return true;
    const hay = `${e.description} ${nameOf(e.paid_by)} ${e.category ?? ''} ${cents(e.amount) / 100} ${e.amount}${e.receipt_id != null ? ' receipt' : ''}`.toLowerCase();
    return hay.includes(q);
  };
  const sorted = useMemo(
    () => [...expenses].sort((a, b) => (newest ? 1 : -1) * String(b.created_at).localeCompare(String(a.created_at)) || b.id - a.id),
    [expenses, newest]
  );
  const shown = sorted.filter(matches);
  const days = [];
  shown.forEach((e) => {
    const key = String(e.created_at).slice(0, 10);
    const last = days[days.length - 1];
    if (last && last.key === key) last.rows.push(e);
    else days.push({ key, rows: [e] });
  });
  const counts = {
    all: expenses.length,
    rc: receiptCount,
    you: expenses.filter((e) => e.paid_by === myId).length,
    100: expenses.filter((e) => cents(e.amount) > 10000).length,
  };
  const paidBy = members
    .map((m) => ({ ...m, paid: cents(analysis.member_metrics.find((x) => x.user_id === m.id)?.paid_amount ?? '0') }))
    .filter((m) => m.paid > 0);

  const toggleRow = (id) => setOpenRows((prev) => {
    const next = new Set(prev);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    return next;
  });
  const setFilterAndTop = (f) => {
    setFilter(f);
    if (scrollRef.current) scrollRef.current.scrollTop = 0;
  };

  // Open an expense, scroll the table to it and flash it for 1.6 s.
  const jump = (id) => {
    setPopup(null);
    setSearch('');
    setFilter('all');
    setOpenRows((prev) => new Set(prev).add(id));
    setFlashId(null);
    requestAnimationFrame(() => requestAnimationFrame(() => {
      setFlashId(id);
      const row = document.getElementById(`xr-${id}`);
      const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
      const behavior = reduced ? 'auto' : 'smooth';
      boxRef.current?.scrollIntoView?.({ behavior, block: 'nearest' });
      if (row && scrollRef.current) scrollRef.current.scrollTo?.({ top: Math.max(0, row.offsetTop - 70), behavior });
    }));
  };
  const toggleView = (key) => setViews((v) => ({ ...v, [key]: !v[key] }));

  // ---- budget check (goals for the last month of the report) ----
  const goalRows = budget ? budgetRows(budget, { perPerson: false }) : [];
  const check = budgetCheck(goalRows);

  const youLine = (e) => {
    const mine = e.shares?.[myId];
    const others = Object.entries(e.shares ?? {}).filter(([id]) => Number(id) !== e.paid_by);
    if (e.paid_by === myId) {
      const owed = others.reduce((s, [, a]) => s + cents(a), 0);
      return owed > 0 ? { bad: true, text: `${others.length} ${others.length === 1 ? 'person owes' : 'people owe'} you ${formatCents(owed)}` } : { bad: false, text: 'Nobody else is in this expense' };
    }
    if (mine == null) return { bad: false, text: 'You’re not part of this expense' };
    return { bad: true, text: `You owe ${nameOf(e.paid_by)} ${formatCents(cents(mine))}` };
  };

  const goEdit = (e) => {
    const [path, state] = editTarget(e, { id: group.id, name: group.name, type: group.group_type });
    navigate(path, { state });
  };

  return (
    <>
      <div className="rd" style={leftHeight ? { '--cap': `${leftHeight}px` } : undefined}>
        <div className="l" ref={leftRef}>
          {titleCard}
          {dd}
          {empty ? (
            <div className="card">
              <h2>No expenses in this range</h2>
              <p className="mute">{group.name} has no expenses for {label} yet. Try another month, or add one.</p>
              <p><Link className="btn" to={`/groups/${group.id}/expenses/new`}>Add expense</Link></p>
            </div>
          ) : (
            <>
              <div className="card sum" role="group" aria-label="Summary">
                <div className="sc1"><small>Total expenses</small><b>{formatCents(totalCents)}</b></div>
                <div className="sc1"><small>Your portion</small><b>{formatCents(cents(me?.share_amount ?? '0'))}</b></div>
                <div className={`sc1 ${youOweHere > 0 ? 'owe' : 'ok'}`}>
                  <small>You still owe</small>
                  <b>{youOweHere > 0 ? formatCents(youOweHere) : 'Paid up ✓'}</b>
                  {youOwe !== youOweHere && <span className="sc-sub">for {label}. Running balance, all months: {formatCents(youOwe)}</span>}
                </div>
              </div>
              <div className="tiles">
                <div className="tile"><div className="v">{paidPct}%</div><div className="k">of expenses you paid (your split: {splitPct}%)</div></div>
                <div className="tile"><div className="v n">{biggest ? whole(cents(biggest.amount)) : '–'}</div><div className="k">Biggest expense{biggest ? `: ${biggest.description}` : ''}</div></div>
              </div>
              <div className="card">
                <h2>Views</h2>
                <div className="vw">
                  <button type="button" className="vi on" onClick={() => { setFilterAndTop('all'); setSearch(''); boxRef.current?.scrollIntoView?.({ block: 'nearest' }); }}>
                    Expenses <span>{expenses.length}</span>
                  </button>
                  <button type="button" className={`vi acc${views.owes ? ' open' : ''}`} aria-expanded={Boolean(views.owes)} aria-controls="vw-owes" onClick={() => { toggleView('owes'); setPopup(null); }}>
                    Who owes what still <span className="rt">{openPeople.length} {openPeople.length === 1 ? 'person' : 'people'} <i className="vc" aria-hidden="true">&#9650;</i></span>
                  </button>
                  <Collapse open={Boolean(views.owes)} id="vw-owes" className="vdraw" inner="vdi">
                    <div className="osum">
                      Still open in {group.name}: <b>{formatCents(owedToYou)}</b> owed to you{youOwe > 0 && <> · <b>{formatCents(youOwe)}</b> you owe</>}
                    </div>
                    <div className="polist">
                      {owes.map((r) => (
                        <div className="po" key={r.member.id}>
                          <span className="pn" style={{ color: r.color }} ref={(el) => { anchors.current[r.member.id] = el; }}><i style={{ background: r.color }} />{r.member.name}</span>
                          {r.direction === 'settled' ? (
                            <span className="pw2 sq">is all settled up</span>
                          ) : (
                            <span className="pw2">
                              {r.direction === 'owes-you' ? 'owes you' : 'you owe'} <b>{formatCents(r.cents)}</b> on{' '}
                              <button type="button" className="pl" aria-haspopup="dialog" aria-expanded={popup?.userId === r.member.id} onClick={() => setPopup((p) => (p?.userId === r.member.id ? null : { userId: r.member.id }))}>
                                {r.list.length} {r.list.length === 1 ? 'expense' : 'expenses'}
                              </button>
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  </Collapse>
                  <ViewRow id="cat" open={views.cat} toggle={toggleView} title="By category" value={cats[0] ? `${categoryLabel(cats[0].category)} ${cats[0].percent}%` : '–'}>
                    <ul className="vlist">
                      {cats.map((c, i) => (
                        <li key={c.category}>
                          <span className="vname">{categoryLabel(c.category)}</span>
                          <span className="vbar" aria-hidden="true"><i style={{ width: `${(c.cents * 100) / Math.max(1, cats[0].cents)}%`, background: colorFor(i) }} /></span>
                          <span className="vamt">{formatCents(c.cents)} · {c.percent}%</span>
                        </li>
                      ))}
                    </ul>
                    {analysis.months.length > 1 && (
                      <ul className="vlist vmonths" aria-label="Month by month">
                        {analysis.months.map((m) => <li key={m.month}><span className="vname">{monthLabel(m.month)}</span><span className="vamt">{formatCents(cents(m.total))}</span></li>)}
                      </ul>
                    )}
                  </ViewRow>
                  <ViewRow id="split" open={views.split} toggle={toggleView} title="Paid vs your split" value={`${paidPct}% vs ${splitPct}%`}>
                    <ul className="vlist">
                      {analysis.member_metrics.map((m) => (
                        <li key={m.user_id}>
                          <span className="vname"><i className="dot" style={{ background: colorOf(m.user_id) }} />{m.user_id === myId ? 'You' : nameOf(m.user_id)}</span>
                          <span className="vamt">paid {formatCents(cents(m.paid_amount))} · share {formatCents(cents(m.share_amount))}{m.configured_percentage != null && ` · goal ${Number(m.configured_percentage)}%`}</span>
                        </li>
                      ))}
                    </ul>
                  </ViewRow>
                  <ViewRow id="big" open={views.big} toggle={toggleView} title="Biggest expenses" value={biggest ? `${biggest.description} ${whole(cents(biggest.amount))}` : '–'}>
                    <ul className="vlist">
                      {[...expenses].sort((a, b) => cents(b.amount) - cents(a.amount)).slice(0, 5).map((e) => (
                        <li key={e.id}><button type="button" className="pl" onClick={() => jump(e.id)}>{e.description}</button><span className="vamt">{formatCents(cents(e.amount))} · {shortDay(e.created_at)}</span></li>
                      ))}
                    </ul>
                  </ViewRow>
                  <ViewRow id="rc" open={views.rc} toggle={toggleView} title="Receipts" value={`${receiptCount} scanned`}>
                    {analysis.store_metrics.length === 0 ? <p className="mute sm">No scanned receipts in this range.</p> : (
                      <ul className="vlist">
                        {analysis.store_metrics.map((s) => (
                          <li key={s.store}><span className="vname">{s.store}</span><span className="vamt">{s.visits} {s.visits === 1 ? 'visit' : 'visits'} · {formatCents(cents(s.total))} · avg {formatCents(cents(s.average_spend))}</span></li>
                        ))}
                      </ul>
                    )}
                  </ViewRow>
                  <ViewRow id="trend" open={views.trend} toggle={toggleView} title="Trends by week" value={trend?.percent == null ? 'n/a' : `${trend.percent >= 0 ? 'up' : 'down'} ${Math.abs(trend.percent)}%`} className="desk-only">
                    {trend ? (
                      <ul className="vlist">
                        <li><span className="vname">Last 7 days</span><span className="vamt">{formatCents(trend.recent)}</span></li>
                        <li><span className="vname">The 7 days before</span><span className="vamt">{formatCents(trend.before)}</span></li>
                      </ul>
                    ) : <p className="mute sm">Not enough expenses to compare weeks.</p>}
                  </ViewRow>
                </div>
              </div>
              <div className="card">
                <h2>Budget check</h2>
                {goalRows.length === 0 ? (
                  <p className="mute sm">No goals set for {monthLabel(to)}. <Link to="/budgets">Set one on Budgets</Link>.</p>
                ) : (
                  <>
                    {check.over.map((r) => (
                      <div className="bc r" key={r.key}><span aria-hidden="true">&#9888;</span><span><b>{r.name}: {r.overPercent}% over</b><small>{whole(r.spent)} spent against a {whole(r.goal)} goal</small></span></div>
                    ))}
                    {check.ok.map((r) => (
                      <div className="bc g" key={r.key}><span aria-hidden="true">&#10003;</span><span><b>{r.name} on track</b><small>{whole(r.goal - r.spent)} left</small></span></div>
                    ))}
                  </>
                )}
              </div>
              <div className="card desk-only">
                <h2>Suggestions</h2>
                {biggest && (
                  <div className="bc"><span><b><span className="tl">{biggest.description}</span> was the biggest shared cost</b><small>{formatCents(cents(biggest.amount))} on {shortDay(biggest.created_at)}, split {Object.keys(biggest.shares ?? {}).length} ways</small></span></div>
                )}
                {cats[0] && cats.length > 1 && (
                  <div className="bc"><span><b><span className="tl">{categoryLabel(cats[0].category)}</span> is {cats[0].percent}% of spending</b><small>{formatCents(cats[0].cents)} of {formatCents(totalCents)} in {label}</small></span></div>
                )}
              </div>
            </>
          )}
        </div>

        <div className="scrollbox" ref={boxRef}>
          <div className="sh">
            <div className="srow">
              <label className="srch">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="M20 20l-3.5-3.5" /></svg>
                <input ref={searchRef} type="search" placeholder="Search expenses, people, amounts" aria-label="Search expenses" value={search} onChange={(e) => { setSearch(e.target.value); if (scrollRef.current) scrollRef.current.scrollTop = 0; }} />
              </label>
              {selects}
            </div>
            <div className="chips" role="group" aria-label="Filter expenses">
              <button type="button" className={`ch${filter === 'all' ? ' on' : ''}`} aria-pressed={filter === 'all'} onClick={() => setFilterAndTop('all')}>All <b>{counts.all}</b></button>
              <button type="button" className={`ch rc${filter === 'rc' ? ' on' : ''}`} aria-pressed={filter === 'rc'} onClick={() => setFilterAndTop('rc')}>{RECEIPT_ICON}Has receipt <b>{counts.rc}</b></button>
              <button type="button" className={`ch${filter === 'you' ? ' on' : ''}`} aria-pressed={filter === 'you'} onClick={() => setFilterAndTop('you')}>You paid <b>{counts.you}</b></button>
              <button type="button" className={`ch${filter === '100' ? ' on' : ''}`} aria-pressed={filter === '100'} onClick={() => setFilterAndTop('100')}>Over $100 <b>{counts[100]}</b></button>
              <button type="button" className={`ch tg${daily ? ' on' : ''}`} role="switch" aria-checked={daily} onClick={() => setDaily((d) => !d)}>Daily totals<span className="tsw" aria-hidden="true"><i /></span></button>
              <button type="button" className="sort" onClick={() => setNewest((n) => !n)} aria-label={`Sorted ${newest ? 'newest' : 'oldest'} first. Press to reverse.`}>{newest ? 'Newest' : 'Oldest'} &#9662;</button>
            </div>
            {paidBy.length > 0 && (
              <>
                <div className="rib" role="img" aria-label={`Who paid ${from === to ? 'this month' : 'in this range'}: ${paidBy.map((m) => `${m.id === myId ? 'You' : m.name} ${formatCents(m.paid)}`).join(', ')}`}>
                  {paidBy.map((m) => <i key={m.id} style={{ flex: m.paid, background: colorOf(m.id) }} />)}
                </div>
                <div className="ribk">Who paid {from === to ? 'this month' : 'in this range'}</div>
              </>
            )}
          </div>
          <div className={`scroll${daily ? ' daily' : ''}`} ref={scrollRef} tabIndex={0} role="region" aria-label="Expenses">
            <div className="xh" aria-hidden="true"><span>Date</span><span>Expense</span><span>Paid by</span><span className="r">Total</span><span className="r">Your share</span><span /></div>
            {listFailed && <div className="empty" role="alert">We couldn’t load the expense list. The numbers on the left are still right.</div>}
            <ul className="rows">
              {days.map((d) => (
                <li className="day" key={d.key}>
                  <ul>
                    {d.rows.map((e) => (
                      <ExpenseRow
                        key={e.id}
                        e={e}
                        open={openRows.has(e.id)}
                        flash={flashId === e.id}
                        onToggle={() => toggleRow(e.id)}
                        onFlashEnd={() => setFlashId(null)}
                        onSlip={() => setSlipId(e.receipt_id)}
                        myId={myId}
                        iOwe={e.paid_by !== myId && owedTo.has(e.paid_by) && e.shares?.[myId] != null && cents(e.shares[myId]) > 0}
                        members={members}
                        order={order}
                        nameOf={nameOf}
                        colorOf={colorOf}
                        youLine={youLine(e)}
                        onEdit={e.can_edit ? () => goEdit(e) : null}
                      />
                    ))}
                  </ul>
                  <div className="dh"><span>{dayHeading(d.rows[0].created_at)}</span><span className="dt">{d.rows.length} {d.rows.length === 1 ? 'expense' : 'expenses'} · {formatCents(d.rows.reduce((s, e) => s + cents(e.amount), 0))}</span></div>
                </li>
              ))}
            </ul>
            {!listFailed && shown.length === 0 && (
              <div className="empty" role="status">{expenses.length === 0 ? 'No expenses in this range.' : 'No expenses match. Try a different filter or clear the search.'}</div>
            )}
          </div>
        </div>
        <div className="ftr">Split · {group.name} · {label} · Amounts update as people pay each other back.</div>
      </div>

      {popup && (
        <OwesPopup
          row={owes.find((r) => r.member.id === popup.userId)}
          anchorEl={anchors.current[popup.userId]}
          colorOf={colorOf}
          nameOf={nameOf}
          myId={myId}
          onJump={jump}
          onClose={() => setPopup(null)}
        />
      )}
      {slipId != null && <SlipDialog receiptId={slipId} groupName={group.name} onClose={() => setSlipId(null)} />}
    </>
  );
}

// One line of the Views list: it opens a drawer with the detail (the mockup only shows the one line; the drawer is
// where the full numbers behind that line live).
function ViewRow({ id, open, toggle, title, value, children, className = '' }) {
  return (
    <>
      <button type="button" className={`vi${open ? ' open' : ''} ${className}`} aria-expanded={Boolean(open)} aria-controls={`vw-${id}`} onClick={() => toggle(id)}>
        {title} <span>{value}</span>
      </button>
      <Collapse open={Boolean(open)} id={`vw-${id}`} className={`vdraw ${className}`} inner="vdi">{children}</Collapse>
    </>
  );
}

// One expense row and its drawer.
function ExpenseRow({ e, open, flash, onToggle, onFlashEnd, onSlip, myId, iOwe, members, order, nameOf, colorOf, youLine, onEdit }) {
  const [hover, setHover] = useState(null); // person id under the wheel's pointer
  const shares = sharesOf(e, order);
  const total = cents(e.amount);
  const myShare = e.shares?.[myId];
  const payer = nameOf(e.paid_by);
  const others = shares.filter((s) => s.id !== e.paid_by);
  const owedByOthers = others.reduce((sum, s) => sum + s.cents, 0);
  const even = isEvenSplit(shares);
  const split = shares.length < members.length && !even ? `Split unevenly, ${shares.length} of ${members.length} people` : `Split ${even ? 'evenly' : 'unevenly'}, ${shares.length} ${shares.length === 1 ? 'person' : 'people'}`;
  const people = shares.map((s) => ({
    id: s.id,
    name: s.id === myId ? 'You' : nameOf(s.id),
    color: colorOf(s.id),
    cents: s.cents,
    owes: s.id === e.paid_by ? (owedByOthers > 0 ? `Paid the whole ${formatCents(total)}; the others owe ${formatCents(owedByOthers)}` : `Paid ${formatCents(total)}`) : `Owes ${payer} ${formatCents(s.cents)}`,
  }));
  const summary = `Who owes what on ${e.description}: ${people.map((p) => `${p.name} ${formatCents(p.cents)}`).join(', ')}`;
  const detailId = `det-${e.id}`;

  return (
    <li className={`xr${open ? ' open' : ''}${flash ? ' flash' : ''}`} id={`xr-${e.id}`} onAnimationEnd={flash ? onFlashEnd : undefined}>
      {/* The whole line opens the details when clicked. For the keyboard, the arrow is the real button. */}
      <div className="xl" onClick={onToggle}>
        <span className="xd">{shortDay(e.created_at)}</span>
        <span className="xe">
          <b>{e.description}</b>
          {e.receipt_id != null && (
            <button type="button" className="rcb" aria-label={`View receipt for ${e.description}`} title="View receipt" onClick={(ev) => { ev.stopPropagation(); onSlip(); }}>{RECEIPT_ICON}</button>
          )}
        </span>
        <span className="xp"><i style={{ background: colorOf(e.paid_by) }} />{payer} paid<span className="xpd"> · {shortDay(e.created_at)}</span></span>
        <span className="xt"><span className="visually-hidden">Total </span>{formatCents(total)}</span>
        <span className={`xs${myShare == null || cents(myShare) === 0 ? ' none' : iOwe ? ' owe' : ''}`}><span className="visually-hidden">{iOwe ? 'You still owe, your share ' : 'Your share '}</span>{formatCents(myShare != null ? cents(myShare) : 0)}</span>
        <button type="button" className="xc" aria-expanded={open} aria-controls={detailId} aria-label={`Details for ${e.description}`}>&#9662;</button>
      </div>
      <Collapse open={open} id={detailId}>
        <div className="dtop">
          <div className={`pw${false ? ' ext' : ''}`}>
            <SplitWheel people={people} total={total} summary={summary} onHover={setHover} />
          </div>
          <div className="dright">
            <div className="meta"><span>Paid by <b>{payer}</b></span><span>{split}</span></div>
            {others.length > 0 ? (
              <div className="stat">
                <div className="sh2">Owe {payer} on this expense:</div>
                <div className="sn" style={{ '--cols': nameColumns(others.length) }}>{others.map((s) => <span key={s.id}><i style={{ background: colorOf(s.id) }} />{s.id === myId ? 'You' : nameOf(s.id)}</span>)}</div>
              </div>
            ) : (
              <div className="stat ok"><div className="bg">Nothing to pay back</div><div className="sb">{payer} is the only person in this expense.</div></div>
            )}
          </div>
        </div>
        <ul className="xg" aria-label="Each person’s share">
          {shares.map((s) => (
            <li key={s.id} className={`${s.id === myId ? 'me' : ''}${hover === s.id ? ' hl' : ''}`}>
              <span><i style={{ background: colorOf(s.id) }} />{s.id === myId ? 'You' : nameOf(s.id)}</span><b>{formatCents(s.cents)}</b>
            </li>
          ))}
        </ul>
        <div className="ft">
          <span className={`you ${youLine.bad ? 'bad' : 'good'}`}>{youLine.text}</span>
          <span className="acts">
            {onEdit && <button type="button" className="alink" onClick={onEdit}>Edit expense</button>}
            {e.receipt_id != null && <button type="button" className="alink rcl" onClick={onSlip}>See Receipt</button>}
          </span>
        </div>
      </Collapse>
    </li>
  );
}

// The real receipt slip, opened from the receipt icon or "See Receipt".
function SlipDialog({ receiptId, groupName, onClose }) {
  const [state, setState] = useState({ status: 'loading' });
  useEffect(() => {
    let cancelled = false;
    getReceipt(receiptId).then((res) => {
      if (cancelled) return;
      setState(res.ok && res.data ? { status: 'ready', receipt: res.data } : { status: 'error' });
    });
    return () => {
      cancelled = true;
    };
  }, [receiptId]);
  const slip = state.status === 'ready' ? receiptSlip(state.receipt) : null;
  return (
    <Dialog title="Receipt" onClose={onClose}>
      {state.status === 'loading' && <p role="status">Loading the receipt…</p>}
      {state.status === 'error' && <Message kind="error" alert>We couldn’t load this receipt.</Message>}
      {slip && (
        <MiniReceipt
          store={state.receipt.store || groupName}
          location={state.receipt.store_location}
          date={formatReceiptDate(state.receipt.receipt_date)}
          lines={slip.lines}
          extras={slip.extras}
          total={slip.total}
        />
      )}
      <div className="btn-row"><button type="button" className="btn btn-ghost" data-autofocus onClick={onClose}>Close</button></div>
    </Dialog>
  );
}
