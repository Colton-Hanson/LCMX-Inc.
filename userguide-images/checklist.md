# User guide browser check

Dec 7, 2026, commit `66bac76`. Retaken with Playwright (Chromium) against the running app. Steps 1 to 10 follow `e2e/test_user_guide.py` with two new accounts. The rest use `seed_monthly_report.py --refresh` data. Unit tests are separate.

- pass | 01-login.png | Log in page | 2026-12-07
- pass | 02-home.png | Home after register | 2026-12-07
- pass | 03-create-group.png | Create a group | 2026-12-07
- pass | 04-home-invite.png | Accept an invitation | 2026-12-07
- pass | 08-group-page.png | Group page | 2026-12-07
- pass | 06-create-event.png | Create an event | 2026-12-07
- pass | 07-add-expense.png | Add an expense | 2026-12-07
- pass | 09-balances.png, 14-settle.png | Balances and partial Pay | 2026-12-07
- pass | 10-group-settings.png, 11-settings.png | Group settings and account settings | 2026-12-07
- pass | 12-phone-group.png, 13-phone-balances.png | Phone width (390 px) | 2026-12-07
- pass | 15-receipt-upload.png | Receipt upload | 2026-12-07
- pass | 16-receipt-review.png | Receipt review (sample receipt marked read in the database; no reader ran) | 2026-12-07
- pass | 17-edit-expense.png | Edit an expense from a receipt | 2026-12-07
- pass | 18-activity.png | Activity | 2026-12-07
- pass | 19-admin-dashboard.png, 20-admin-denied.png | Site admin dashboard and Access denied | 2026-12-07
- pass | 21-budgets.png | Budgets | 2026-12-07
- pass | 22-report.png | Monthly report | 2026-12-07
- pass | 23-notifications.png | Notifications | 2026-12-07
- pass | 24-recurring.png | Recurring bill | 2026-12-07
