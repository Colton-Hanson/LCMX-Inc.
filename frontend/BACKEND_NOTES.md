# Back end: ideas that could help (updated Dec 6, Sprint 8/10)

Sprint 8 (the iteration 8 backend branch) solved four of the Sprint 7 items, so they are gone from this list: the receipt amounts (tax, tip, fees, discount and total are saved and returned), the `receipt_id` on every expense in the list, the dead end for scanned expenses (they are edited with `GET` and `PUT /receipts/{id}/confirmed` and deleted with `DELETE /expenses/{id}`), and `GET /users` needing a login. What is left, most helpful first:

1. **Who can edit or delete an expense (decided Dec 6, needs to be told to the backend team and the scrum master).** The rule: the person who made an expense OR a group admin can edit ANY expense, scanned ones included. Delete stays group-admin only. The front end follows the server's `can_edit` and `can_delete` flags, so nothing is hard-coded. The backend change and its tests are in `backend/CHANGES_DEC6.md`. `projectrequirements.md` still says only admins can edit, so the scrum master has to update it.
2. **Old pictures.** The 7-day clean-up exists (`scripts/cleanup_receipt_pictures.py`) but nothing runs it. It needs a daily schedule on the machine that hosts the backend. The same goes for `python -m scripts.process_recurring_expenses` (monthly copies of recurring bills).
3. **What was already paid back, per expense.** The Monthly Report shows what each person owes on one expense, but the backend does not keep "this person already paid this share back" per expense, only the net balance between two people. So the report says "Owe {payer} on this expense" and takes "Who owes what still" from `GET /balances`. If settlements were recorded against expenses, the report could show the mockup's exact "Still need payment from" list.
4. **Small ones.**
    - The seed script does not give users names (only people who set one in Settings have one). The front end then shows the start of the email, like "Bob".
    - The admin session and the customer session share one cookie name. Logging in as admin on the same browser replaces the customer login (and every customer route then answers 403 and is logged). Fine for the demo if admin is opened in a separate browser profile.

Already available, so nothing needed here: balances rows include each expense with its date, so the front end can sort rows by date on its own.
