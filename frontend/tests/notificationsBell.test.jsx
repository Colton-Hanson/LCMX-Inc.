// Tests for the notifications bell. The API module is mocked, so no backend is needed.
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';
import NotificationsBell from '../src/components/NotificationsBell.jsx';
import * as api from '../src/api/notifications.js';
import { checkA11y } from './a11y.js';

vi.mock('../src/api/notifications.js');

const ok = (data) => ({ ok: true, status: 200, data });
const rows = [
  { id: 1, kind: 'expense', event_type: 'expense_created', group_name: 'Apartment 4B', title: 'Pizza', amount: '24.00', at: '2026-12-05T18:00:00Z', is_read: false },
  { id: 2, kind: 'settlement', group_name: 'Apartment 4B', amount: '10.00', at: '2026-12-04T18:00:00Z', is_read: true },
];

beforeEach(() => {
  vi.resetAllMocks();
  api.getUnreadCount.mockResolvedValue(ok({ unread_count: 1 }));
  api.getNotifications.mockResolvedValue(ok(rows));
  api.markNotificationRead.mockResolvedValue(ok({}));
  api.markAllNotificationsRead.mockResolvedValue(ok({}));
});

describe('Notifications bell', () => {
  it('caps the badge at 99+ and keeps the same text in the button name', async () => {
    api.getUnreadCount.mockResolvedValue(ok({ unread_count: 139 }));
    render(<NotificationsBell />);
    const bell = await screen.findByRole('button', { name: 'Notifications, 99+ new' });
    expect(bell).toHaveTextContent('99+');
  });

  it('shows the unread count and the list', async () => {
    render(<NotificationsBell />);
    const bell = await screen.findByRole('button', { name: 'Notifications, 1 new' });
    await userEvent.click(bell);
    expect(await screen.findByText(/New expense: Pizza \$24\.00 · Apartment 4B/)).toBeInTheDocument();
    expect(screen.getByText(/Payment \$10\.00/)).toBeInTheDocument();
    expect(await checkA11y()).toHaveNoViolations();
  });

  it('marks one row read and lowers the count', async () => {
    render(<NotificationsBell />);
    await userEvent.click(await screen.findByRole('button', { name: 'Notifications, 1 new' }));
    await userEvent.click(await screen.findByRole('button', { name: /Pizza/ }));
    expect(api.markNotificationRead).toHaveBeenCalledWith(1);
    expect(await screen.findByRole('button', { name: 'Notifications' })).toHaveAttribute('aria-expanded', 'true');
  });

  it('marks all read and closes with Escape', async () => {
    render(<NotificationsBell />);
    await userEvent.click(await screen.findByRole('button', { name: 'Notifications, 1 new' }));
    await userEvent.click(await screen.findByRole('button', { name: 'Mark all read' }));
    expect(api.markAllNotificationsRead).toHaveBeenCalled();
    await userEvent.keyboard('{Escape}');
    expect(screen.queryByRole('region', { name: 'Notifications' })).not.toBeInTheDocument();
  });
});
