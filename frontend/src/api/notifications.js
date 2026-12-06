// Backend calls for the notifications bell.
//   GET /notifications   GET /notifications/unread-count   PUT /notifications/{id}/read   PUT /notifications/read-all
import { API_PREFIX, request } from './http.js';

export const getNotifications = () => request('GET', `${API_PREFIX}/notifications`);
export const getUnreadCount = () => request('GET', `${API_PREFIX}/notifications/unread-count`);
export const markNotificationRead = (id) => request('PUT', `${API_PREFIX}/notifications/${id}/read`);
export const markAllNotificationsRead = () => request('PUT', `${API_PREFIX}/notifications/read-all`);
