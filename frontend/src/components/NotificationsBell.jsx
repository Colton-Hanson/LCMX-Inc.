import { useEffect, useId, useRef, useState } from 'react';
import { describeNotification } from '../lib/notificationText.js';
import { useLiveNotifications } from '../hooks/useLiveNotifications.js';
import NotificationToasts from './NotificationToasts.jsx';

const WHEN = new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric' });
const VISIBLE_POPUPS = 3;

// Bell with an unread badge. Opens a list; rows can be marked read one by one or all at once.
// Popups are only for notifications that arrive while this page is open.
export default function NotificationsBell() {
  const { count, items, error, popups, dismissPopup, refresh, markOneRead, markAllRead } = useLiveNotifications();
  const [open, setOpen] = useState(false);
  const wrapRef = useRef(null);
  const buttonRef = useRef(null);
  const menuId = useId();

  useEffect(() => {
    if (!open) return undefined;
    refresh();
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
  }, [open, refresh]);

  const label = count > 0 ? `Notifications, ${count} new` : 'Notifications';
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
        {count > 0 && <span className="bell-badge" aria-hidden="true">{count > 99 ? '99+' : count}</span>}
      </button>
      <span className="visually-hidden" aria-live="polite">{count > 0 ? `${count} new notifications` : ''}</span>
      {open && (
        <div className="bell-popover" id={menuId} role="region" aria-label="Notifications">
          <div className="bell-head">
            <p className="bell-title">Notifications</p>
            {count > 0 && <button type="button" className="bell-all" onClick={markAllRead}>Mark all read</button>}
          </div>
          {error && <p className="error form-error text-danger small mb-1" role="alert">{error}</p>}
          {!items && !error && <p className="bell-empty" role="status">Loading…</p>}
          {items && items.length === 0 && <p className="bell-empty">You’re all caught up.</p>}
          {items && items.length > 0 && (
            <ul className="bell-list">
              {items.map((n) => (
                <li key={n.id}>
                  <button type="button" className={`bell-item${n.is_read ? '' : ' is-new'}`} onClick={() => markOneRead(n)}>
                    {!n.is_read && <span className="bell-dot" aria-hidden="true" />}
                    <span className="bell-text">
                      {describeNotification(n)}
                      <span className="bell-when">{n.at ? WHEN.format(new Date(n.at)) : ''}{n.is_read ? '' : ' · new, tap to mark read'}</span>
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
      <NotificationToasts
        popups={popups.slice(0, VISIBLE_POPUPS)}
        onDismiss={dismissPopup}
        onOpen={() => setOpen(true)}
      />
    </div>
  );
}
