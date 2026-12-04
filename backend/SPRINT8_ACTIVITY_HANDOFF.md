# Activity and notifications (It8-10)

- `GET /activity`: existing list shape, with `activity_id`, `event_type`, `group_id`, `actor_id`, `is_read`, and `is_notification` on new events. Use `activity_id` as the UI key when present; `id` is still the expense or settlement ID for those events. Membership entries have `kind: membership` and may have `amount: null`.
- `GET /notifications`: list of the current user's notifications (newest first); `id` is the notification ID, `resource_id` is the related expense/settlement ID when available.
- `GET /notifications/unread-count`: `{ "unread_count": 2 }`.
- `PUT /notifications/{id}/read`: `{ "id": 123, "is_read": true }`.
- `PUT /notifications/read-all`: `{ "marked_read": 2 }`.

All require normal user authentication. Notifications honor the existing profile preferences at the time of the event. Activity is recorded even when notifications are disabled. The actor does not receive their own notification. Expense updates include affected old and new participants; settlements include both parties. Invite/removal events include the target and actor. Older expenses and settlements remain visible in the activity feed, but no historical notifications are generated. No external email or push delivery is needed.
