// Tests for the notifications bell. The API module is mocked, so no backend is needed.
import { render, screen, within, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';
import NotificationsBell from '../src/components/NotificationsBell.jsx';
import NotificationToasts, { NOTIFICATION_POPUP_MS } from '../src/components/NotificationToasts.jsx';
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

  it('does not pop up notifications that were already waiting', async () => {
    render(<NotificationsBell />);
    expect(await screen.findByRole('button', { name: 'Notifications, 1 new' })).toBeInTheDocument();
    expect(screen.queryByRole('status', { name: 'New notifications' })).not.toBeInTheDocument();
  });

  it('pops up a notification that arrives while the page is open', async () => {
    api.getNotifications.mockResolvedValueOnce(ok([])).mockResolvedValue(ok(rows));
    render(<NotificationsBell />);
    expect(await screen.findByRole('button', { name: 'Notifications' })).toBeInTheDocument();
    expect(screen.queryByRole('status', { name: 'New notifications' })).not.toBeInTheDocument();

    await act(async () => {
      window.dispatchEvent(new Event('focus'));
    });
    const popup = await screen.findByRole('status', { name: 'New notifications' });
    expect(popup).toHaveTextContent('New expense: Pizza $24.00 · Apartment 4B');
    expect(await checkA11y()).toHaveNoViolations();
    await userEvent.click(within(popup).getByRole('button', { name: /Pizza/ }));
    expect(screen.getByRole('region', { name: 'Notifications' })).toBeInTheDocument();
    expect(api.markNotificationRead).not.toHaveBeenCalled();
  });

  it('counts extras on the third line when several arrive together', async () => {
    const batch = [1, 2, 3, 4].map((id) => ({
      id,
      kind: 'expense',
      event_type: 'expense_created',
      group_name: 'Apartment 4B',
      title: `Item ${id}`,
      amount: '1.00',
      at: '2026-12-05T18:00:00Z',
      is_read: false,
    }));
    api.getNotifications.mockResolvedValueOnce(ok([])).mockResolvedValue(ok(batch));
    render(<NotificationsBell />);
    await screen.findByRole('button', { name: 'Notifications' });
    await act(async () => {
      window.dispatchEvent(new Event('focus'));
    });
    const popup = await screen.findByRole('status', { name: 'New notifications' });
    expect(popup).toHaveTextContent('New expense: Item 1 $1.00 · Apartment 4B');
    expect(popup).toHaveTextContent('New expense: Item 2 $1.00 · Apartment 4B');
    expect(popup).toHaveTextContent('2 more are in the bell');
    expect(popup).not.toHaveTextContent('Item 3');
  });

  it('dismisses a popup from its close button without marking it read', async () => {
    api.getNotifications.mockResolvedValueOnce(ok([])).mockResolvedValue(ok(rows));
    render(<NotificationsBell />);
    await screen.findByRole('button', { name: 'Notifications' });
    await act(async () => {
      window.dispatchEvent(new Event('focus'));
    });
    const popup = await screen.findByRole('status', { name: 'New notifications' });
    await userEvent.click(within(popup).getByRole('button', { name: 'Dismiss notification' }));
    expect(screen.queryByRole('status', { name: 'New notifications' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Notifications, 1 new' })).toBeInTheDocument();
    expect(api.markNotificationRead).not.toHaveBeenCalled();
  });

  it('the popup has no accessibility violations', async () => {
    render(
      <NotificationToasts
        popups={[{ id: 'notification-1', text: 'New expense: Pizza $24.00 · Apartment 4B' }]}
        onDismiss={() => {}}
        onOpen={() => {}}
      />
    );
    expect(screen.getByRole('status', { name: 'New notifications' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Dismiss notification' })).toBeInTheDocument();
    expect(await checkA11y()).toHaveNoViolations();
  });

  it('hides a popup on its own after a few seconds', () => {
    vi.useFakeTimers();
    const onDismiss = vi.fn();
    render(
      <NotificationToasts
        popups={[{ id: 'notification-1', text: 'New expense: Pizza $24.00 · Apartment 4B' }]}
        onDismiss={onDismiss}
        onOpen={() => {}}
      />
    );
    act(() => { vi.advanceTimersByTime(NOTIFICATION_POPUP_MS); });
    expect(onDismiss).toHaveBeenCalledWith('notification-1');
    vi.useRealTimers();
  });
});
