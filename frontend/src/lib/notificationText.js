import { formatCents, toCents } from './money.js';

// One line of text for a notification, shared by the bell list and the popup.
export function describeNotification(n) {
  const amount = n.amount != null ? ` ${formatCents(toCents(n.amount) ?? 0)}` : '';
  const where = n.group_name ? ` · ${n.group_name}` : '';
  if (n.kind === 'settlement') return `Payment${amount}${where}`;
  if (n.kind === 'membership') return `${n.title || 'Group change'}${where}`;
  const verbs = { expense_updated: 'Updated', expense_deleted: 'Removed', receipt_confirmed: 'Receipt added' };
  const verb = verbs[n.event_type] || 'New expense';
  return `${verb}: ${n.title || 'expense'}${amount}${where}`;
}

// At most three popups. A bigger batch keeps the two newest lines and counts the rest.
export function notificationPopups(items) {
  const shown = items.length > 3 ? items.slice(0, 2) : items;
  const popups = shown.map((item) => ({
    id: `notification-${item.id}`,
    text: describeNotification(item),
  }));
  if (items.length > 3) {
    const extra = items.length - 2;
    popups.push({
      id: `notification-more-${items[0].id}-${extra}`,
      text: `${extra} more are in the bell`,
    });
  }
  return popups;
}
