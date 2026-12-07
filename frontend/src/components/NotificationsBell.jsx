import { useCallback, useEffect, useId, useRef, useState } from 'react';
import { getNotifications, getUnreadCount, markAllNotificationsRead, markNotificationRead } from '../api/notifications.js';
import { formatCents, toCents } from '../lib/money.js';

const WHEN = new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric' });

// One line of text for a notification row.
function describe(n) {
  const amount = n.amount != null ? ` ${formatCents(toCents(n.amount) ?? 0)}` : '';
  const where = n.group_name ? ` · ${n.group_name}` : '';
  if (n.kind === 'settlement') return `Payment${amount}${where}`;
  if (n.kind === 'membership') return `${n.title || 'Group change'}${where}`;
  const verbs = { expense_updated: 'Updated', expense_deleted: 'Removed', receipt_confirmed: 'Receipt added' };
  const verb = verbs[n.event_type] || 'New expense';
  return `${verb}: ${n.title || 'expense'}${amount}${where}`;
}

// Bell with an unread badge. Opens a list; rows can be marked read one by one or all at once.
// The count refreshes when the page loads and when the window gets focus.
export default function NotificationsBell() {
  const [count, setCount] = useState(0);
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState(null);
  const [error, setError] = useState('');
  const wrapRef = useRef(null);
  const buttonRef = useRef(null);
  const menuId = useId();

  const refreshCount = useCallback(() => {
    getUnreadCount().then((res) => {
      if (res.ok && typeof res.data?.unread_count === 'number') setCount(res.data.unread_count);
    });
  }, []);

  useEffect(() => {
    refreshCount();
    window.addEventListener('focus', refreshCount);
    return () => window.removeEventListener('focus', refreshCount);
  }, [refreshCount]);

  useEffect(() => {
    if (!open) return undefined;
    setError('');
    getNotifications().then((res) => {
      if (res.ok && Array.isArray(res.data)) setItems(res.data.slice(0, 20));
      else setError('We couldn’t load notifications. Try again.');
    });
    const onPointerDown = (e) => {
      if (!wrapRef.current.contains(e.target)) setOpen(false);
    };
    const onKeyDown = (e) => {
      if (e.key === 'Escape') {
        setOpen(false);
        buttonRef.current.focus();
      }
    };
    document.addEventListener('pointerdown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('pointerdown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [open]);

  async function readOne(n) {
    if (n.is_read) return;
    const res = await markNotificationRead(n.id);
    if (!res.ok) return setError('We couldn’t mark that as read. Try again.');
    setItems((list) => list.map((x) => (x.id === n.id ? { ...x, is_read: true } : x)));
    setCount((c) => Math.max(0, c - 1));
  }

  async function readAll() {
    const res = await markAllNotificationsRead();
    if (!res.ok) return setError('We couldn’t mark them as read. Try again.');
    setItems((list) => (list || []).map((x) => ({ ...x, is_read: true })));
    setCount(0);
  }

  // The name must contain the badge's visible text (WCAG 2.5.3), so both use the same "99+" cap.
  const shown = count > 99 ? '99+' : String(count);
  const label = count > 0 ? `Notifications, ${shown} new` : 'Notifications';
  return (
    <div className="bell-menu" ref={wrapRef}>
      <button
        ref={buttonRef}
        type="button"
        className="bell-button"
        aria-label={label}
        aria-expanded={open}
        aria-controls={open ? menuId : undefined}
        onClick={() => setOpen((o) => !o)}
      >
        <svg className="ic" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">
          <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
          <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
        </svg>
        {count > 0 && <span className="bell-badge" aria-hidden="true">{shown}</span>}
      </button>
      <span className="visually-hidden" aria-live="polite">{count > 0 ? `${count} new notifications` : ''}</span>
      {open && (
        <div className="bell-popover" id={menuId} role="region" aria-label="Notifications">
          <div className="bell-head">
            <p className="bell-title">Notifications</p>
            {count > 0 && <button type="button" className="bell-all" onClick={readAll}>Mark all read</button>}
          </div>
          {error && <p className="error form-error text-danger small mb-1" role="alert">{error}</p>}
          {!items && !error && <p className="bell-empty" role="status">Loading…</p>}
          {items && items.length === 0 && <p className="bell-empty">You’re all caught up.</p>}
          {items && items.length > 0 && (
            <ul className="bell-list">
              {items.map((n) => (
                <li key={n.id}>
                  <button type="button" className={`bell-item${n.is_read ? '' : ' is-new'}`} onClick={() => readOne(n)}>
                    {!n.is_read && <span className="bell-dot" aria-hidden="true" />}
                    <span className="bell-text">
                      {describe(n)}
                      <span className="bell-when">{n.at ? WHEN.format(new Date(n.at)) : ''}{n.is_read ? '' : ' · new, tap to mark read'}</span>
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
