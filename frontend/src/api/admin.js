// Activity and the admin screens. Same { ok, status, data } shape as the other API modules.

import { API_PREFIX, request } from './http.js';

export const getActivity = () => request('GET', `${API_PREFIX}/activity`);

export const adminLogin = ({ email, password }) =>
  request('POST', `${API_PREFIX}/admin/login`, { email: String(email ?? '').trim().toLowerCase(), password });

export const getAdminSummary = () => request('GET', `${API_PREFIX}/admin/summary`);
