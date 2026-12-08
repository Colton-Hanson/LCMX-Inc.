import { useEffect, useRef } from 'react';

export const NOTIFICATION_POPUP_MS = 8000;

// Short-lived notices for notifications that arrived while this page was open.
export default function NotificationToasts({ popups, onDismiss, onOpen }) {
  const timers = useRef(new Map());
  const onDismissRef = useRef(onDismiss);
  onDismissRef.current = onDismiss;

  useEffect(() => {
    const live = new Set(popups.map((popup) => popup.id));
    for (const [id, timer] of timers.current) {
      if (!live.has(id)) {
        clearTimeout(timer);
        timers.current.delete(id);
      }
    }
    for (const popup of popups) {
      if (timers.current.has(popup.id)) continue;
      timers.current.set(popup.id, setTimeout(() => {
        timers.current.delete(popup.id);
        onDismissRef.current(popup.id);
      }, NOTIFICATION_POPUP_MS));
    }
  }, [popups]);

  useEffect(() => () => {
    for (const timer of timers.current.values()) clearTimeout(timer);
  }, []);

  if (popups.length === 0) return null;

  return (
    <div className="notice-popups" role="status" aria-label="New notifications">
      {popups.map((popup) => (
        <div className="notice-popup" key={popup.id}>
          <button type="button" className="notice-popup-text" onClick={onOpen}>{popup.text}</button>
          <button type="button" className="notice-popup-close" aria-label="Dismiss notification" onClick={() => onDismiss(popup.id)}>
            <span aria-hidden="true">×</span>
          </button>
        </div>
      ))}
    </div>
  );
}
