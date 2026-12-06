// Tests for the Activity page rows: expenses and payments show an amount, membership rows do not.
import { screen } from '@testing-library/react';
import { vi } from 'vitest';
import * as api from '../src/api/auth.js';
import * as groupsApi from '../src/api/groups.js';
import * as adminApi from '../src/api/admin.js';
import { renderApp, me, ok } from './helpers.jsx';

vi.mock('../src/api/auth.js');
vi.mock('../src/api/groups.js');
vi.mock('../src/api/admin.js');

beforeEach(() => {
  vi.resetAllMocks();
  api.getProfile.mockResolvedValue(ok(me));
  groupsApi.getPendingInvitations.mockResolvedValue(ok([]));
  adminApi.getActivity.mockResolvedValue(ok([
    { kind: 'membership', id: 1, activity_id: 1, title: 'Member joined', group_name: 'Apartment 4B', amount: null, at: '2026-12-06T10:00:00Z' },
    { kind: 'expense', id: 2, activity_id: 2, title: 'Pizza', group_name: 'Apartment 4B', amount: '24.00', at: '2026-12-05T10:00:00Z' },
    { kind: 'settlement', id: 3, activity_id: 3, title: 'Payment', group_name: 'Lake Weekend', amount: '12.50', at: '2026-12-04T10:00:00Z' },
  ]));
});

describe('Activity page', () => {
  it('shows no dollar sign for a membership row, and the amount for expenses and payments', async () => {
    renderApp('/activity');
    const joined = (await screen.findByText('Member joined')).closest('.row-item');
    expect(joined).not.toHaveTextContent('$');
    expect(joined).toHaveTextContent('Apartment 4B · Group');
    expect(screen.getByText('Pizza').closest('.row-item')).toHaveTextContent('$24.00');
    expect(screen.getByText('Payment').closest('.row-item')).toHaveTextContent('$12.50');
  });
});
