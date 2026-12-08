import { useCallback, useEffect, useRef, useState } from 'react';
import { getNotifications, markAllNotificationsRead, markNotificationRead } from '../api/notifications.js';
import { notificationPopups } from '../lib/notificationText.js';

export const NOTIFICATION_POLL_MS = 15000;

const LIST_LIMIT = 20;

// Polls while the tab is visible. The first successful response only fills the bell;
// a popup is for an unread id that arrives after that.
export function useLiveNotifications() {
  const [count, setCount] = useState(0);
  const [items, setItems] = useState(null);
  const [error, setError] = useState('');
  const [popups, setPopups] = useState([]);
  const seeded = useRef(false);
  const seen = useRef(new Set());
  const readIds = useRef(new Set());
  const itemsRef = useRef(null);
  const pollRef = useRef(() => {});

  const dismissPopup = useCallback((id) => {
    setPopups((list) => list.filter((popup) => popup.id !== id));
  }, []);

  const applyRows = useCallback((rows) => {
    const next = rows.map((row) => (readIds.current.has(row.id) ? { ...row, is_read: true } : row));
    for (const row of rows) {
      if (row.is_read) readIds.current.delete(row.id);
    }
    if (!seeded.current) {
      seeded.current = true;
      for (const row of next) seen.current.add(row.id);
    } else {
      const fresh = [];
      for (const row of next) {
        if (!row.is_read && !seen.current.has(row.id)) fresh.push(row);
      }
      for (const row of next) seen.current.add(row.id);
      if (fresh.length > 0) setPopups((list) => [...list, ...notificationPopups(fresh)]);
    }
    const visible = next.slice(0, LIST_LIMIT);
    itemsRef.current = visible;
    setCount(next.filter((row) => !row.is_read).length);
    setItems(visible);
    setError('');
  }, []);

  useEffect(() => {
    let cancelled = false;
    let timer = null;
    let requestSeq = 0;

    async function poll() {
      const seq = ++requestSeq;
      let res;
      try {
        res = await getNotifications();
      } catch {
        return;
      }
      if (cancelled || seq !== requestSeq) return;
      if (!res || res.ok !== true || !Array.isArray(res.data)) {
        setError('We couldn’t load notifications. Try again.');
        return;
      }
      applyRows(res.data);
    }

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
    }

    function start() {
      stop();
      if (document.visibilityState === 'hidden') return;
      timer = setInterval(() => {
        if (document.visibilityState !== 'hidden') poll();
      }, NOTIFICATION_POLL_MS);
    }

    function onVisibility() {
      if (document.visibilityState === 'hidden') stop();
      else {
        poll();
        start();
      }
    }

    function onFocus() {
      if (document.visibilityState !== 'hidden') poll();
    }

    pollRef.current = poll;
    if (document.visibilityState !== 'hidden') {
      poll();
      start();
    }
    document.addEventListener('visibilitychange', onVisibility);
    window.addEventListener('focus', onFocus);
    return () => {
      cancelled = true;
      stop();
      document.removeEventListener('visibilitychange', onVisibility);
      window.removeEventListener('focus', onFocus);
    };
  }, [applyRows]);

  const refresh = useCallback(() => {
    pollRef.current();
  }, []);

  const markOneRead = useCallback(async (n) => {
    if (n.is_read) return;
    const res = await markNotificationRead(n.id);
    if (!res || !res.ok) {
      setError('We couldn’t mark that as read. Try again.');
      return;
    }
    readIds.current.add(n.id);
    const next = (itemsRef.current || []).map((row) => (row.id === n.id ? { ...row, is_read: true } : row));
    itemsRef.current = next;
    setItems(next);
    setCount((current) => Math.max(0, current - 1));
  }, []);

  const markAllRead = useCallback(async () => {
    const res = await markAllNotificationsRead();
    if (!res || !res.ok) {
      setError('We couldn’t mark them as read. Try again.');
      return;
    }
    for (const row of itemsRef.current || []) {
      if (!row.is_read) readIds.current.add(row.id);
    }
    const cleared = (itemsRef.current || []).map((row) => ({ ...row, is_read: true }));
    itemsRef.current = cleared;
    setItems(cleared);
    setCount(0);
  }, []);

  return { count, items, error, popups, dismissPopup, refresh, markOneRead, markAllRead };
}
