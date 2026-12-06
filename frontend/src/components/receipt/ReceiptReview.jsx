// Check and assign (SCRUM-134): fix what the AI read, pick who shares each item, see each person's
// share live, then save it as an expense. Nothing is saved to an expense until Save expense.
import { useId, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import Avatar, { avatarClass } from '../Avatar.jsx';
import Icon from '../Icons.jsx';
import { labelsFor } from '../../lib/people.js';
import Message from '../Message.jsx';
import ExpandText from './ExpandText.jsx';
import MiniReceipt from './MiniReceipt.jsx';
import PeoplePicker from './PeoplePicker.jsx';
import PictureSection from './PictureSection.jsx';
import { messageFromResult } from '../../lib/apiErrors.js';
import { CATEGORY_PRESETS, EXPENSE_TITLE_MAX_LENGTH, validateCategory } from '../../lib/expenseValidators.js';
import { allocateReceiptAmount } from '../../lib/receiptAllocation.js';
import { breakdownSlipRows, receiptBreakdown } from '../../lib/receiptBreakdown.js';
import { formatReceiptDate } from '../../lib/money.js';
import { lineCents, shareTotals, slipDate, slipLines, splitByWeights, splitEvenly, toQuantity } from '../../lib/receiptMath.js';
import { formatCents, formatMoney, toBasisPoints, toCents } from '../../lib/splits.js';

const UNASSIGNED = 'Not assigned yet. It is left out of everyone’s share until you pick someone.';

// Receipts print a product code before the name ("2457600 SUMMER DRES"). It means nothing to the people sharing the
// receipt and fills the box, so a long number at the start of a freshly read item is dropped. (A saved receipt that is
// being edited keeps its names exactly as they were saved.)
const withoutProductCode = (name) => {
  const cleaned = String(name ?? '').replace(/^\s*\d{5,}\s+(?=\S)/, '');
  return cleaned || name;
};

// New receipt: every item starts with everyone in. Editing a saved receipt (confirmed given): each item starts with
// the people who already have a share of it (nobody when it was left out), and keeps its saved shares until you touch it.
const startRows = (receipt, everyone, confirmed) =>
  [...((confirmed ? confirmed.items : receipt.items) ?? [])]
    .sort((a, b) => (a.position ?? 0) - (b.position ?? 0))
    .map((item, index) => {
      const saved = confirmed ? (item.shares ?? []).filter((s) => everyone.includes(s.user_id)) : null;
      return {
        key: item.id ?? `new-${index}`,
        id: item.id ?? null,
        name: (confirmed ? item.name : withoutProductCode(item.name)) ?? '',
        qty: String(item.quantity ?? 1),
        price: formatCents(toCents(item.unit_price) ?? 0),
        people: confirmed ? saved.map((s) => s.user_id) : everyone,
        savedShares: saved && saved.length > 0 ? saved : null, // sent back unchanged until the row is touched
        touched: false,
      };
    });

// True when what the receipt printed does not match its own numbers. The printed total includes tax, tip and fees
// (and takes off any discount), so those are added to the items before comparing; comparing the items alone would flag
// every receipt that has tax.
function printedMismatch(receipt, sumCents) {
  const printed = toCents(receipt.total);
  const part = (value) => toCents(value) ?? 0;
  const extras = part(receipt.tax) + part(receipt.tip) + part(receipt.fees) - Math.abs(part(receipt.discount ?? receipt.discounts));
  const expected = sumCents + extras;
  if (printed !== null && printed !== expected) {
    return extras === 0
      ? `The items add up to ${formatMoney(sumCents)}, but the receipt total says ${formatMoney(printed)}.`
      : `The items plus tax, tip and fees add up to ${formatMoney(expected)}, but the receipt total says ${formatMoney(printed)}.`;
  }
  const off = (receipt.items ?? []).some((item) => {
    const line = toCents(item.line_total);
    const unit = toCents(item.unit_price);
    return line !== null && unit !== null && line !== unit * (Number(item.quantity) || 0);
  });
  return off ? 'Some item totals on the receipt don’t match the quantity times the price.' : '';
}

// Builds the confirm body's assignments. Each item with a price is split evenly in cents between the people on it,
// so the shares add up to the item's total. Items with no price or nobody on them are left out.
//   rows    [{ cents, in: [userId] }]   itemIds  the saved id of each row, in the same order
export function buildAssignments(rows, itemIds, creatorId) {
  return rows
    .map((row, index) => ({ row, id: itemIds[index] }))
    .filter(({ row }) => row.cents > 0 && row.in.length > 0)
    .map(({ row, id }) => {
      const parts = row.splitShares ?? splitEvenly(row.cents, row.in, creatorId);
      return {
        item_id: id,
        shares: row.in.filter((userId) => parts[userId] > 0).map((userId) => ({ user_id: userId, amount: formatCents(parts[userId]) })),
      };
    });
}

// The items for PUT /receipts/{id}/confirmed (editing a saved receipt). Every item goes in with its id; an item
// nobody is on is sent with no shares (left out); a row you did not touch keeps its saved shares exactly.
export function buildEditItems(rows) {
  return rows.map((row) => {
    const item = { ...(row.id == null ? {} : { id: row.id }), name: row.name.trim(), quantity: toQuantity(row.qty), unit_price: formatCents(toCents(row.price)) };
    if (row.splitShares) return { ...item, shares: Object.entries(row.splitShares).filter(([, c]) => c > 0).map(([id, c]) => ({ user_id: Number(id), amount: formatCents(c) })) };
    if (!row.touched && row.savedShares) return { ...item, shares: row.savedShares.map((s) => ({ user_id: s.user_id, amount: s.amount })) };
    if (row.in.length > 0 && row.cents > 0) return { ...item, member_ids: row.in };
    return item;
  });
}

//   members      the group's members [{ user_id, email, is_admin }]
//   events       the group's events [{ id, name }] for the optional Event picker
//   saveItems(items)    saves the item list, resolves to the API result
//   saveExpense(body)   confirms the receipt as an expense, resolves to the API result
//   onSaved({ description, cents, count })  called after the expense is saved
//   removePicture, loadPicture  optional delete and fetch calls for the preview page
//   confirmed    set when editing a saved receipt: the GET /receipts/{id}/confirmed payload. Items are then saved together
//                with the expense (PUT), not one by one, and the button says "Save changes".
//   creatorId    who gets leftover cents first (the person who made the expense; the person saving a new receipt)
export default function ReceiptReview({ receipt, members, events = [], myId, groupName, saveItems, saveExpense, onSaved, onExpired, removePicture, loadPicture, confirmed = null, creatorId = myId, initialCategory = '', cancelTo = null }) {
  const editing = Boolean(confirmed);
  const manual = !editing && receipt.file_type === 'img'; // typed in by hand: no picture, and items are added here
  const ids = useId();
  const shortNames = labelsFor(members);
  const people = members.map((m) => ({ id: m.user_id, name: m.user_id === myId ? `${shortNames[m.user_id]} (you)` : shortNames[m.user_id] }));
  const allIds = people.map((p) => p.id);
  const [onReceipt, setOnReceipt] = useState(allIds);
  const [rows, setRows] = useState(() => startRows(receipt, allIds, confirmed));
  const [store, setStore] = useState((editing ? confirmed.store : receipt.store) ?? '');
  const [expenseName, setExpenseName] = useState(editing ? confirmed.description ?? '' : '');
  const [category, setCategory] = useState(editing ? confirmed.category ?? '' : initialCategory);
  const [categoryError, setCategoryError] = useState('');
  const [splitMode, setSplitMode] = useState('even'); // 'even' | 'percent' | 'custom': how the receipt is shared between the people
  const [typed, setTyped] = useState({}); // what was typed for each person in Percentage / Custom: { userId: '25' }
  const [paidBy, setPaidBy] = useState(editing && allIds.includes(confirmed.paid_by) ? confirmed.paid_by : allIds.includes(myId) ? myId : allIds[0]);
  const [eventId, setEventId] = useState(editing && confirmed.event_id != null ? String(confirmed.event_id) : ''); // '' means no event
  const [openKey, setOpenKey] = useState(null); // which people panel is open
  const [dirty, setDirty] = useState(false);
  const [itemsNote, setItemsNote] = useState(''); // 'saving' | 'saved' | ''
  const [itemsError, setItemsError] = useState('');
  const [tried, setTried] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');
  const savingRef = useRef(false);

  const order = allIds.filter((id) => onReceipt.includes(id));
  const receiptPeople = people.filter((p) => order.includes(p.id));
  const checked = rows.map((row) => {
    const cents = lineCents(row.qty, row.price);
    return {
      ...row,
      cents,
      in: order.filter((id) => row.people.includes(id)),
      badName: row.name.trim() === '',
      badQty: toQuantity(row.qty) === null,
      badPrice: toCents(row.price) === null,
    };
  });
  const anyBad = checked.some((r) => r.badName || r.badQty || r.badPrice);
  // A row of a saved receipt that you have not touched keeps its saved shares exactly (they may not be even).
  const keptShares = (r) => (!r.touched && r.savedShares ? Object.fromEntries(r.savedShares.map((s) => [s.user_id, toCents(s.amount) ?? 0])) : undefined);
  // Percentage and Custom: every item is shared between its people in the typed proportions instead of evenly. The shares
  // are explicit, so the server saves exactly these cents (then adds each person's part of the tax and tip, which the
  // allocation below copies).
  const weights = {};
  let weightsOk = true;
  order.forEach((id) => {
    const w = splitMode === 'percent' ? toBasisPoints(typed[id] ?? '') : toCents(typed[id] ?? '');
    weights[id] = w ?? 0;
    if (w === null) weightsOk = false;
  });
  const weighted = splitMode !== 'even' && weightsOk && Object.values(weights).some((w) => w > 0);
  const withSplit = checked.map((r) => ({ ...r, splitShares: weighted && r.cents > 0 && r.in.length > 0 ? splitByWeights(r.cents, r.in, weights, creatorId) : undefined }));
  const totals = shareTotals(withSplit.map((r) => ({ cents: r.cents ?? 0, people: r.in, shares: r.splitShares ?? keptShares(r) })), order, creatorId);
  const flagged = checked.filter((r) => r.in.length === 0).length;
  // The numbers under the items. When editing, the saved amounts stand in for what the AI found.
  const amountsSource = editing ? { ...receipt, ...confirmed, items: confirmed.items } : receipt;
  const breakdown = receiptBreakdown(amountsSource, totals.total);
  // What each person pays, worked out exactly like the server does it (tax, tip and fees included, leftover cents
  // to the creator first), so the cents on this screen are the cents that get saved.
  const itemShares = Object.fromEntries(Object.entries(totals.shares).filter(([, cents]) => cents > 0).map(([id, cents]) => [id, cents]));
  const allocation = allocateReceiptAmount({ totalCents: breakdown.totalCents, itemSubtotalCents: totals.total, itemShares, creatorId });
  const mismatch = editing ? '' : printedMismatch(receipt, totals.total);
  // The typed shares must add up: percentages to 100, dollar amounts to what is being split.
  const typedSum = order.reduce((sum, id) => sum + (weights[id] ?? 0), 0);
  const splitProblem =
    splitMode === 'percent' && (!weightsOk || typedSum !== 10000)
      ? `The percentages must add up to 100%. They add up to ${(typedSum / 100).toFixed(2).replace(/\.?0+$/, '')}%.`
      : splitMode === 'custom' && (!weightsOk || typedSum !== allocation.amount)
        ? `The amounts must add up to ${formatMoney(allocation.amount)}. They add up to ${formatMoney(typedSum)}.`
        : '';
  const canSave = !anyBad && !splitProblem && totals.assigned > 0 && breakdown.totalCents > 0 && !submitting;

  const change = (key, patch) => {
    setRows((list) => list.map((row) => (row.key === key ? { ...row, ...patch } : row)));
    if ('name' in patch || 'qty' in patch || 'price' in patch) {
      setDirty(true);
      setItemsNote('');
    }
    if ('qty' in patch || 'price' in patch || 'people' in patch) {
      setRows((list) => list.map((row) => (row.key === key ? { ...row, touched: true } : row)));
    }
  };

  // A receipt typed by hand: add an item (it must get a name and a price before saving) or remove one.
  const addItem = () => {
    setRows((list) => [...list, { key: `new-${Date.now()}-${list.length}`, id: null, name: '', qty: '1', price: '', people: onReceipt, savedShares: null, touched: false }]);
    setDirty(true);
    setItemsNote('');
  };
  const removeItem = (key) => {
    setRows((list) => list.filter((row) => row.key !== key));
    setDirty(true);
    setItemsNote('');
  };

  // Changing who is on the receipt puts them in, or takes them out of, every item.
  function changeReceiptPeople(next) {
    const added = next.filter((id) => !onReceipt.includes(id));
    setRows((list) => list.map((row) => ({ ...row, touched: true, people: [...row.people.filter((id) => next.includes(id)), ...added] })));
    setOnReceipt(next);
  }

  // Sends the whole item list. Returns the saved items (with their ids) or null when it did not save.
  async function sendItems() {
    if (savingRef.current) return null;
    savingRef.current = true;
    setItemsError('');
    setItemsNote('saving');
    const res = await saveItems(
      checked.map((r) => ({ id: r.id, name: r.name.trim(), quantity: toQuantity(r.qty), unit_price: formatCents(toCents(r.price)) }))
    );
    savingRef.current = false;
    if (res.status === 401) {
      onExpired?.();
      return null;
    }
    if (!res.ok) {
      setItemsNote('');
      setItemsError(messageFromResult(res, 'We couldn’t save your changes to the items. Please try again.'));
      return null;
    }
    // The reply lists the items in the order we sent them. Keep their ids so the next save does not add them twice.
    const saved = Array.isArray(res.data?.items) ? res.data.items : [];
    setRows((list) => list.map((row, index) => ({ ...row, id: saved[index]?.id ?? row.id })));
    setDirty(false);
    setItemsNote('saved');
    return saved;
  }

  // Switching the split starts the typed boxes from what is on screen now, so nothing jumps.
  function chooseMode(mode) {
    if (mode === splitMode) return;
    if (mode !== 'even') {
      const next = {};
      let used = 0;
      order.forEach((id, index) => {
        const cents = allocation.shares[id] ?? 0;
        if (mode === 'percent') {
          // Coming from Even: an even split of 100%, the leftover hundredths to the creator first (14.29 x 4 and 14.28 x 3 for seven).
          // Coming from Custom: the percents of the amounts typed.
          const evenBp = splitEvenly(10000, order, creatorId);
          const bp = splitMode === 'even' ? evenBp[id] : index === order.length - 1 ? 10000 - used : allocation.amount ? Math.round((cents * 10000) / allocation.amount) : 0;
          used += bp;
          next[id] = (bp / 100).toFixed(2);
        } else {
          next[id] = formatCents(cents);
        }
      });
      setTyped(next);
    }
    setSplitMode(mode);
  }

  const saveOnBlur = () => {
    if (!editing && dirty && !anyBad) sendItems(); // a saved receipt's items go with the Save changes request instead
  };

  async function save() {
    setTried(true);
    setSubmitError('');
    const categoryProblem = validateCategory(category);
    setCategoryError(categoryProblem);
    if (!canSave || categoryProblem) return;
    setSubmitting(true);
    let itemIds = checked.map((r) => r.id);
    if (!editing && dirty) {
      const saved = await sendItems();
      if (!saved) return setSubmitting(false);
      itemIds = saved.map((item) => item.id);
    }
    const description = ((editing ? expenseName.trim() : '') || store.trim() || 'Receipt').slice(0, EXPENSE_TITLE_MAX_LENGTH);
    // The amounts we show are sent too: the total becomes the server's authoritative total, so the saved cents are the
    // cents on this screen. (Subtotal is what the items add up to; the server refuses a subtotal that does not match.)
    const amounts = {
      subtotal: formatCents(totals.total),
      total: formatCents(breakdown.totalCents),
      ...Object.fromEntries(['tax', 'tip', 'fees', 'discount'].filter((k) => amountsSource[k] != null).map((k) => [k, String(amountsSource[k])])),
    };
    const res = await saveExpense({
      paid_by: paidBy,
      description,
      ...(category.trim() ? { category: category.trim().replace(/\s+/g, ' ') } : {}),
      ...(eventId === '' ? {} : { event_id: Number(eventId) }),
      ...amounts,
      ...(editing
        ? { store: store.trim() || null, store_location: confirmed.store_location ?? null, items: buildEditItems(withSplit) }
        : { assignments: buildAssignments(withSplit, itemIds, creatorId) }),
    });
    if (res.status === 401) return onExpired?.();
    if (!res.ok) {
      setSubmitting(false);
      return setSubmitError(messageFromResult(res, 'We couldn’t save the expense. Please try again.'));
    }
    const count = Object.keys(res.data?.shares ?? {}).length || order.filter((id) => totals.shares[id] > 0).length;
    // The server's own amount is what was saved; it equals allocation.amount.
    const savedCents = toCents(res.data?.amount) ?? allocation.amount;
    onSaved({ description, cents: savedCents, count });
  }

  const pickLabel = (count) => (count === 0 ? 'Nobody' : count === order.length ? `Everyone (${count})` : `${count} of ${order.length}`);
  const saveHelp = splitProblem || (anyBad ? 'Fix the highlighted items to save.' : totals.assigned === 0 ? 'Pick who shares at least one item to save.' : '');

  return (
    <div className="rv-cols rv">
      <section className="panel rv-main" aria-labelledby={`${ids}-found`}>
        <h2 id={`${ids}-found`}>{manual ? 'The items on your receipt' : 'What the AI found'}</h2>
        <div className="rv-fields">
          <div className="s7-field wide">
            <label htmlFor={`${ids}-store`}>Store</label>
            <input id={`${ids}-store`} className="form-in" type="text" autoComplete="off" maxLength={EXPENSE_TITLE_MAX_LENGTH} value={store} aria-describedby={`${ids}-store-help`} onChange={(e) => setStore(e.target.value)} />
            <p className="sm-mute" id={`${ids}-store-help`}>{editing ? 'The store printed on the receipt.' : 'This becomes the name of the expense.'}</p>
          </div>
          <div className="s7-field">
            <label htmlFor={`${ids}-date`}>Date</label>
            <input id={`${ids}-date`} className="form-in" type="text" readOnly value={formatReceiptDate(receipt.receipt_date) || 'Not found'} />
          </div>
        </div>
        <div className="rv-fields">
          <div className="s7-field">
            <label htmlFor={`${ids}-group`}>Group</label>
            <input id={`${ids}-group`} className="form-in" type="text" readOnly value={groupName} />
          </div>
          <div className="s7-field">
            <label htmlFor={`${ids}-paid`}>Paid by</label>
            <select id={`${ids}-paid`} className="form-in" value={paidBy} onChange={(e) => setPaidBy(Number(e.target.value))}>
              {people.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
        </div>

        <div className="rv-fields">
          {editing && (
            <div className="s7-field wide">
              <label htmlFor={`${ids}-name`}>Expense name</label>
              <input id={`${ids}-name`} className="form-in" type="text" autoComplete="off" maxLength={EXPENSE_TITLE_MAX_LENGTH} value={expenseName} onChange={(e) => setExpenseName(e.target.value)} />
            </div>
          )}
          <div className="s7-field">
            <label htmlFor={`${ids}-cat`}>Category (optional)</label>
            <input
              id={`${ids}-cat`}
              className="form-in"
              type="text"
              list={`${ids}-cats`}
              autoComplete="off"
              maxLength={30}
              placeholder="Pick one or type your own"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              onBlur={() => setCategoryError(validateCategory(category))}
              aria-invalid={categoryError ? 'true' : undefined}
              aria-describedby={categoryError ? `${ids}-cat-err` : undefined}
            />
            <datalist id={`${ids}-cats`}>{CATEGORY_PRESETS.map((c) => <option key={c} value={c} />)}</datalist>
            {categoryError && <p id={`${ids}-cat-err`} className="error form-error text-danger small mb-0" role="alert">{categoryError}</p>}
          </div>
        </div>

        {events.length > 0 && (
          <div className="rv-fields">
            <div className="s7-field">
              <label htmlFor={`${ids}-event`}>Event (optional)</label>
              <select id={`${ids}-event`} className="form-in" value={eventId} onChange={(e) => setEventId(e.target.value)}>
                <option value="">No event</option>
                {events.map((ev) => <option key={ev.id} value={ev.id}>{ev.name}</option>)}
              </select>
            </div>
          </div>
        )}

        <div className="rv-who">
          <div className="rv-who-text">
            <p className="fw-bold">Who’s on this receipt?</p>
            <p className="sm-mute">Set this once. Every item starts with all of them in.</p>
          </div>
          <PeoplePicker
            people={people}
            selected={order}
            onChange={changeReceiptPeople}
            label={order.length === people.length ? `Everyone (${order.length})` : `${order.length} of ${people.length}`}
            name="Who is on this receipt"
            open={openKey === 'receipt'}
            onToggle={() => setOpenKey(openKey === 'receipt' ? null : 'receipt')}
          />
        </div>

        <div>
          <div className="irow head" aria-hidden="true">
            <span>Item</span><span>Qty</span><span>Price</span><span>Who is in</span><span style={{ textAlign: 'right' }}>Split</span>
          </div>
          {checked.map((row, index) => {
            const title = row.name.trim() || `item ${index + 1}`;
            const count = row.in.length;
            return (
              <div key={row.key} className={`irow${count === 0 ? ' is-flag' : ''}`} role="group" aria-label={`Item ${index + 1}: ${title}`}>
                <label className="rv-cell rv-name">
                  <span className="rv-lab">{`Item #${index + 1}`}</span>
                  <input className="form-in" type="text" autoComplete="off" value={row.name} aria-label="Item name" aria-invalid={row.badName} onChange={(e) => change(row.key, { name: e.target.value })} onBlur={saveOnBlur} />
                </label>
                <label className="rv-cell rv-qty">
                  <span className="rv-lab">Qty</span>
                  <input className="form-in" type="text" inputMode="numeric" autoComplete="off" value={row.qty} aria-label={`Quantity for ${title}`} aria-invalid={row.badQty} onChange={(e) => change(row.key, { qty: e.target.value })} onBlur={saveOnBlur} />
                </label>
                <label className="rv-cell rv-price">
                  <span className="rv-lab">Price</span>
                  <input className="form-in" type="text" inputMode="decimal" autoComplete="off" value={row.price} aria-label={`Price for ${title}`} aria-invalid={row.badPrice} onChange={(e) => change(row.key, { price: e.target.value })} onBlur={saveOnBlur} />
                </label>
                <div className="rv-whocell" style={{ display: 'contents' }}>
                  <PeoplePicker
                    people={receiptPeople}
                    selected={row.in}
                    onChange={(next) => change(row.key, { people: next })}
                    label={pickLabel(count)}
                    name={`Who is in on ${title}`}
                    open={openKey === row.key}
                    onToggle={() => setOpenKey(openKey === row.key ? null : row.key)}
                  />
                </div>
                <span className="eachc">
                  {row.cents === null || count === 0 ? '-' : count === 1 ? formatMoney(row.cents) : `${formatMoney(Math.floor(row.cents / count))} each`}
                </span>
                {manual && (
                  <button type="button" className="btn btn-ghost btn-s rv-remove" onClick={() => removeItem(row.key)} aria-label={`Remove ${title}`}>
                    <Icon name="trash" size={16} />
                  </button>
                )}
                {count === 0 && (
                  <p className="flagmsg"><Icon name="alert" /><span>{UNASSIGNED}</span></p>
                )}
              </div>
            );
          })}
        </div>
        {manual && (
          <div className="d-flex flex-wrap align-items-center gap-3">
            <button type="button" className="btn btn-tint btn-s" onClick={addItem}>
              <Icon name="plus" size={18} />
              Add item
            </button>
            {rows.length === 0 && <p className="sm-mute mb-0">Add the first item on the receipt: a name, how many, and the price of one.</p>}
          </div>
        )}
        {tried && anyBad && (
          <Message kind="error" alert>Some items need fixing. Each needs a name, a whole number quantity, and a price like 4.79.</Message>
        )}
        {itemsError && <Message kind="error" alert>{itemsError}</Message>}
        <p className="sm-mute" role="status">{itemsNote === 'saving' ? 'Saving your changes…' : itemsNote === 'saved' ? 'Changes saved.' : ''}</p>
        <dl className="rv-kv rv-breakdown" aria-label="Receipt amounts">
          <dt>Items subtotal</dt><dd>{formatMoney(breakdown.itemsCents)}</dd>
          {breakdown.taxTipFeesCents !== 0 && <><dt>Tax, tip &amp; fees</dt><dd>{formatMoney(breakdown.taxTipFeesCents)}</dd></>}
          {breakdown.discountCents !== 0 && <><dt>Discount</dt><dd>{`-${formatMoney(breakdown.discountCents)}`}</dd></>}
        </dl>
        <div className="rv-total">
          <span>Receipt total</span>
          <span className="rv-money">{formatMoney(breakdown.totalCents)}</span>
        </div>
      </section>

      <div className="rv-side">
        <section className="panel" aria-labelledby={`${ids}-share`}>
          <h2 id={`${ids}-share`}>Everyone’s share</h2>
          <div className="seg rv-split-seg" role="group" aria-label="How to split this receipt">
            {[['even', 'Even'], ['custom', 'Custom'], ['percent', 'Percentage']].map(([mode, text]) => (
              <button key={mode} type="button" className={splitMode === mode ? 'is-on' : ''} aria-pressed={splitMode === mode} onClick={() => chooseMode(mode)}>{text}</button>
            ))}
          </div>
          {splitMode !== 'even' && <p className="sm-mute mb-0">{splitMode === 'percent' ? 'Type each person’s percent. They must add up to 100%.' : `Type what each person pays. They must add up to ${formatMoney(allocation.amount)}.`}</p>}
          <div className="bar" role="img" aria-label="Each person’s share of the assigned items">
            {receiptPeople.map((p) => (
              <i key={p.id} className={avatarClass(p.name)} style={{ width: `${allocation.amount ? ((allocation.shares[p.id] ?? 0) / allocation.amount) * 100 : 0}%` }} />
            ))}
          </div>
          <div aria-live="polite">
            {receiptPeople.length === 0 && <p className="sm-mute">Nobody is on this receipt yet.</p>}
            {receiptPeople.map((p) => (
              <div className="prow" key={p.id}>
                <Avatar text={p.name} />
                <ExpandText>{p.name}</ExpandText>
                {splitMode === 'percent' ? (
                  <label className="rv-typed"><input className="form-in" inputMode="decimal" aria-label={`Percent for ${p.name}`} value={typed[p.id] ?? ''} onChange={(e) => setTyped((t) => ({ ...t, [p.id]: e.target.value }))} /><span aria-hidden="true">%</span></label>
                ) : splitMode === 'custom' ? (
                  <label className="rv-typed"><span aria-hidden="true">$</span><input className="form-in" inputMode="decimal" aria-label={`Amount for ${p.name}`} value={typed[p.id] ?? ''} onChange={(e) => setTyped((t) => ({ ...t, [p.id]: e.target.value }))} /></label>
                ) : (
                  <span className="pct">{allocation.amount ? `${Math.round(((allocation.shares[p.id] ?? 0) / allocation.amount) * 100)}%` : '0%'}</span>
                )}
                <span className="rv-money">
                  {allocation.leftoverIds.includes(p.id) && (
                    <>
                      <span className="split-extra" aria-hidden="true">+1¢ </span>
                      <span className="visually-hidden">Includes an extra cent. </span>
                    </>
                  )}
                  {formatMoney(allocation.shares[p.id] ?? 0)}
                </span>
              </div>
            ))}
          </div>
          <dl className="rv-kv">
            <dt>Items subtotal</dt><dd>{formatMoney(breakdown.itemsCents)}</dd>
            {breakdown.taxTipFeesCents !== 0 && <><dt>Tax, tip &amp; fees</dt><dd>{formatMoney(breakdown.taxTipFeesCents)}</dd></>}
            {breakdown.discountCents !== 0 && <><dt>Discount</dt><dd>{`-${formatMoney(breakdown.discountCents)}`}</dd></>}
            <dt>Receipt total</dt><dd>{formatMoney(breakdown.totalCents)}</dd>
            {breakdown.totalCents - allocation.amount > 0 && <><dt>Left out (not assigned)</dt><dd>{formatMoney(breakdown.totalCents - allocation.amount)}</dd></>}
            <dt className="is-strong">Split between people</dt><dd>{formatMoney(allocation.amount)}</dd>
          </dl>
          {allocation.leftoverIds.length > 0 && (
            <p className="sm-mute" role="status">
              {allocation.leftoverIds.length} leftover {allocation.leftoverIds.length === 1 ? 'cent' : 'cents'} added to{' '}
              {allocation.leftoverIds.map((id) => people.find((p) => p.id === id)?.name).join(', ')} so the shares add up to the cent.
            </p>
          )}
          {flagged > 0 && (
            <Message kind="warn" role="status">
              {`${flagged} ${flagged === 1 ? 'item is' : 'items are'} not assigned yet. ${formatMoney(breakdown.totalCents - allocation.amount)} is left out of the split.`}
            </Message>
          )}
          {mismatch && <Message kind="warn" role="status">{mismatch} Check the prices. You can still save.</Message>}
          {submitError && <Message kind="error" alert>{submitError}</Message>}
          <div className="btn-row">
            <button type="button" className="btn btn-tint" disabled={!canSave} aria-describedby={saveHelp ? `${ids}-save-help` : undefined} onClick={save}>
              {submitting ? (editing ? 'Saving changes…' : 'Saving expense…') : editing ? 'Save changes' : 'Save expense'}
            </button>
            <Link className="btn btn-ghost" to={cancelTo ?? (editing ? `/groups/${receipt.group_id}` : '/home')}>Cancel</Link>
          </div>
          {saveHelp && <p className="strong-sm" id={`${ids}-save-help`}>{saveHelp}</p>}
          <p className="sm-mute">
            {editing
              ? 'Saving changes updates this expense and everyone’s balances. The expense is kept, only what you changed is different.'
              : 'Saving adds this to the group’s expenses and updates balances. Cancel throws away what the AI found.'}
          </p>
        </section>

        <section className="panel" aria-labelledby={`${ids}-slip`}>
          <h2 id={`${ids}-slip`}>Your receipt</h2>
          <MiniReceipt
            store={receipt.store}
            location={receipt.store_location}
            date={slipDate(receipt.receipt_date)}
            lines={slipLines(checked.map((r) => ({ id: r.key, name: r.name, quantity: toQuantity(r.qty) ?? 1, unit_price: r.price, line_total: r.cents === null ? null : formatCents(r.cents) })))}
            extras={breakdownSlipRows(breakdown)}
            total={formatCents(breakdown.totalCents)}
          />
          {receipt.file_type !== 'img' && (
            <PictureSection
              receipt={receipt}
              myId={myId}
              isAdmin={members.some((m) => m.user_id === myId && m.is_admin)}
              onExpired={onExpired}
              load={loadPicture}
              remove={removePicture}
            />
          )}
        </section>
      </div>
    </div>
  );
}
