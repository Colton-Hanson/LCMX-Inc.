import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { formatCents } from '../../lib/money.js';
import { shortDay } from '../../lib/reportView.js';

// The little window that opens from "Who owes what still" when you press a person's expense count.
// It has the person's name and what is still open, a search box, and one row per expense (date, name, amount, who it
// is paid to). Pressing a row jumps to that expense in the table. It floats next to the name it came from, with a
// small arrow, and closes with the X, Escape, or a press outside it.
//
//   row       one entry from owesRows(): { member, direction, cents, list }
//   anchorEl  the name it points at
//   colorOf   (userId) -> colour
//   nameOf    (userId) -> display name
//   onJump    (expenseId) -> opens that row in the table
export default function OwesPopup({ row, anchorEl, colorOf, nameOf, myId, onJump, onClose }) {
  const [query, setQuery] = useState('');
  const boxRef = useRef(null);
  const [place, setPlace] = useState({ left: 0, top: 0, width: 440, below: false, arrow: 24 });
  const name = row.member.name;
  const youOwe = row.direction === 'you-owe';

  // Place it next to the anchor, above if there is room, otherwise below, and keep it inside the page.
  useLayoutEffect(() => {
    if (!anchorEl || !boxRef.current) return;
    const page = document.documentElement.clientWidth;
    const width = Math.min(440, page - 24);
    const r = anchorEl.getBoundingClientRect();
    const height = boxRef.current.offsetHeight;
    const left = Math.max(12, Math.min(r.left, page - width - 12));
    const above = r.top > height + 20;
    setPlace({
      left: left + window.scrollX,
      top: (above ? r.top - height - 12 : r.bottom + 12) + window.scrollY,
      width,
      below: !above,
      arrow: Math.max(16, Math.min(width - 28, r.left + 16 - left)),
    });
  }, [anchorEl, row]);

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') {
        onClose();
        anchorEl?.focus?.();
      }
    };
    const onDown = (e) => {
      if (boxRef.current?.contains(e.target) || anchorEl?.contains(e.target)) return;
      onClose();
    };
    let width = window.innerWidth;
    const onResize = () => {
      if (window.innerWidth !== width) onClose();
      width = window.innerWidth;
    };
    document.addEventListener('keydown', onKey);
    document.addEventListener('pointerdown', onDown);
    window.addEventListener('resize', onResize);
    return () => {
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('pointerdown', onDown);
      window.removeEventListener('resize', onResize);
    };
  }, [anchorEl, onClose]);

  const q = query.trim().toLowerCase();
  const shown = row.list.filter(({ expense }) => !q || `${expense.description} ${nameOf(expense.paid_by)} ${expense.amount}`.toLowerCase().includes(q));

  return createPortal(
    <div
      ref={boxRef}
      className={`pop${place.below ? ' below' : ''}${place.width < 420 ? ' narrow' : ''}`}
      role="dialog"
      aria-label={`${name}: open expenses`}
      style={{ left: place.left, top: place.top, width: place.width }}
    >
      <div className="ph2">
        <span className="tt">
          <b style={{ color: row.color }}>{name}</b>
          <em>{youOwe ? `you still owe ${formatCents(row.cents)}` : `still owes you ${formatCents(row.cents)}`}</em>
        </span>
        <span className="ps">
          <label className="psi">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="M20 20l-3.5-3.5" /></svg>
            <input placeholder="Search" aria-label={`Search ${name}’s expenses`} value={query} onChange={(e) => setQuery(e.target.value)} autoFocus />
          </label>
        </span>
        <button type="button" className="xb" aria-label="Close" onClick={() => { onClose(); anchorEl?.focus?.(); }}>&#10005;</button>
      </div>
      <div className="lh" aria-hidden="true"><span>Date</span><span>Expense</span><span>Owes</span><span>Pay to</span></div>
      <div className="pl2">
        {shown.map(({ expense, cents }) => (
          <button type="button" key={expense.id} className="pr" onClick={() => onJump(expense.id)}>
            <span className="d">{shortDay(expense.created_at)}</span>
            <span className="nm">{expense.description}</span>
            <span className="am">{formatCents(cents)}</span>
            <span className="to">
              to <i style={{ background: colorOf(expense.paid_by) }} />
              <b>{expense.paid_by === myId ? 'You' : nameOf(expense.paid_by)}</b>
            </span>
          </button>
        ))}
        {shown.length === 0 && <div className="pnone">{row.list.length === 0 ? 'No expenses from this report are behind this amount.' : 'No matches'}</div>}
      </div>
      <span className="pc" style={{ left: place.arrow }} aria-hidden="true" />
    </div>,
    document.body
  );
}
