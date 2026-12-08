# Shared Expense Management Tool - Frontend

The live app is [https://shared-expense-management-tool.onrender.com](https://shared-expense-management-tool.onrender.com). The steps below run it on your own computer.

## How to run it

You need Node.js 22 or newer. The backend must already be running (see the main README).

### The frontend

Open a terminal in the `frontend/` folder and run:

```
npm install     # one time
npm run dev     # starts the app at http://localhost:5173
npm test        # runs the automated tests
npm run build   # only needed for deployment
```

Two Windows tips:
- If PowerShell blocks `npm`, type `npm.cmd` instead.
- Run the tests from a terminal whose folder path starts with an upper-case drive letter (`C:\...`, not `c:\...`). Otherwise hundreds of tests can fail with "Invalid Chai property".

### The receipt reader

It lives in the `receipt-reader` folder at the top of the repo, and **the backend starts it automatically** in a background thread, so there is nothing extra to run. Upload a receipt in the app: it goes from "uploaded" to "reading" to "read", and the review screen opens.

- It reads with Cole's fine-tuned model first (over Tailscale) and falls back to Haiku when that is unreachable.
- The Haiku API key is optional and only Cole's machine has one, so nobody else needs to add it. Without it there is no fallback, and a receipt the main model cannot read is marked failed.
- Its log lines show up in the backend terminal. Set `RECEIPT_READER_AUTOSTART=0` for the backend to turn it off.

Good to know:
- On Cole's machine the key lives only in `receipt-reader\.env`. Git ignores that file. Never commit it. The Haiku fallback runs at medium effort with thinking off.
- The reader never changes the backend. It only reads `backend/.env` to find the database.
- Its own tests (no network): run `.venv\Scripts\python.exe -m pytest` from that folder.

## What the frontend covers, by sprint

Sprint 1: SCRUM-11 Register, SCRUM-12 Login.

Sprint 2: SCRUM-38 Settings page, SCRUM-39 Route guards, SCRUM-40 Inline validation errors, SCRUM-41 Responsive and screen-reader pass.

Sprint 3: SCRUM-71 Pending invites on Home, SCRUM-68 Create group, SCRUM-70 Create event, SCRUM-69 Group settings.

Sprint 4: SCRUM-83 Add expense, SCRUM-84 Split picker, SCRUM-85 Balances.

Sprint 5: demo week, no frontend tickets.

Sprint 6: SCRUM-112 Receipt upload screen, SCRUM-114 Reading screen and summary, SCRUM-115 Error screens, SCRUM-116 Check the items placeholder.

Sprint 7: SCRUM-134 Check and assign (receipt review), SCRUM-135 Edit and delete expense, SCRUM-136 Settle up, SCRUM-137 Delete receipt picture. (SCRUM-133, the receipt reader, lives in `receipt-reader/` and is started by the backend.)

Sprint 8 and 10 (Dec 6; the full handoff is `SPRINT_8_10_FRONTEND_HANDOFF.md`): SCRUM-149 category, due date and "repeats monthly" on Add expense. SCRUM-150 Budgets page. SCRUM-151 Monthly Report page (the mockup's Analysis page). SCRUM-152 notifications bell with an unread badge. Receipt screens now show tax, tip and fees and the real total; saved scanned expenses can be edited and deleted. SCRUM-158 keyboard, screen-reader and axe pass (see `SPRINT7_FRONTEND_HANDOFF.md`, "Sprint 8 and 10").

React + Vite. Lives in the `frontend/` folder. For the database and backend setup, follow the main README. For what the frontend still needs from the backend, see `SPRINT7_FRONTEND_HANDOFF.md` (latest), `SPRINT6_FRONTEND_HANDOFF.md`, `SPRINT4_FRONTEND_HANDOFF.md` and `BACKEND_NOTES.md`.

## More about running it
**Does the backend need to be running?** For most things, yes. The login and register pages open without it, but logging in, registering, and the home and settings pages won't work until it's up (set it up with the main README). Add expense and Balances also need the Sprint 4 database migrations: run `alembic upgrade head` from `backend/` once.

**`npm run build`** isn't needed while developing. It's for deployment: it packs the app into plain files in a `dist/` folder that a web server can hand out.

Windows PowerShell blocking `npm`? Use `npm.cmd` instead, or run this once in the VS Code terminal (or any PowerShell window): `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

**Backend on a different port?** You only need this if you started the backend on a port other than 8000, for example with `uvicorn app.main:app --reload --port 9000`. In that case, start the frontend with the same number. In the commands below, 9000 is just the example, so type the port you used there instead:
- Windows (PowerShell / VS Code terminal): `$env:BACKEND_URL="http://localhost:9000"; npm run dev`
- Mac/Linux: `BACKEND_URL=http://localhost:9000 npm run dev`

**How the frontend and backend connect:** the browser only talks to the frontend (`http://localhost:5173`). Any request starting with `/api` gets passed along to the backend by the dev server in `vite.config.js`, which drops the `/api` part first (`/api/auth/login` reaches the backend as `/auth/login`).

## Pages
| URL | Page | What it does |
|---|---|---|
| `/register` | `RegisterPage.jsx` (SCRUM-11) | Email and password checks, then logs the user in and goes to `/home` |
| `/login` | `LoginPage.jsx` (SCRUM-12) | One generic message for a wrong email or password |
| `/home` | `HomePage.jsx` (SCRUM-71) | Greeting, three balance cards (Owed to you and You owe open Balances, the month card opens the Monthly Report), Add an expense (first on a phone), "Your groups" (teal names with the pie mark) and "Pending invites" with Accept and Decline. Recent activity is a column on the right: the 10 newest entries, no scrolling, "See all" at the top and "+N more entries" at the bottom, both to Activity. |
| `/groups` | `GroupsPage.jsx` | Pending invites at the top, then a card for each of your groups (teal outline, teal name with the pie mark, fills teal while pressed) and a Create group button |
| `/groups/new` | `CreateGroupPage.jsx` (SCRUM-68) | Group name, type, and people to invite by email. Cancel saves nothing. Success opens the group page. |
| `/groups/:groupId` | `GroupPage.jsx` | The group's name, type, events, members and recent expenses, with buttons for Add expense, New event and Group settings. Recent expenses and Events each have Expand all / Collapse all. A monthly bill shows "Repeats monthly · next due <date>" and a copy the backend made shows "Monthly copy". Each event is its own section with the pie logo and one caret: closed it says who paid and how many split it; open it lists each payer in name order with their expenses and "Owed to <payer>: <names and amounts>". |
| `/groups/:groupId/events/new` | `CreateEventPage.jsx` (SCRUM-70) | Event name, then All members or Pick members (shown by short name, like "Alice R."). Create event stays off while nobody is selected. |
| `/groups/:groupId/settings` | `GroupSettingsPage.jsx` (SCRUM-69) | Member list with Admin, Member and Pending, add a member, remove with a balance warning. A Default split card sets how new expenses in the group start (Even, or a percentage for each member). Make admin is turned off for now. |
| `/expenses/new` and `/groups/:groupId/expenses/new` | `AddExpensePage.jsx` (SCRUM-83, 84, 149) | Enter by hand: one expense with a title, total, who paid, category (four suggestions or your own), due date, "Repeats monthly" (needs a due date), "Create a receipt" (ticked by default; it shows or hides the mini receipt beside the split), an optional event, and who is in the split (Even, Custom or Percentage) with each person's share shown live. The "Who is in this expense?" box puts everyone in or takes everyone out. Save expense or Cancel. A user with no group sees a prompt to create one. |
| `/balances` | `BalancesPage.jsx` (SCRUM-85, SCRUM-136) | Two totals, then "Who owes you" and "Who you owe" (one row per person per group), opening on the current month when it has expenses. Each row: the person (teal), the group, and the one expense or "N expenses" with a caret; the amount, its day and Mark received or Pay sit on the right. Opening a row lists its expenses across the row with Edit under each amount. Pay and Mark received open a dialog. Settlement history shows the other person in teal and "(manual)" in yellow. Editing an expense from here returns here. |
| `/report` | `ReportPage.jsx` (SCRUM-151) | Monthly Report, built from the mockup's Analysis page. Left: the three numbers (Total expenses, Your portion, You still owe), the "% you paid" and Biggest expense tiles, Views (Expenses, Who owes what still with a window per person, By category, Paid vs your split, Biggest expenses, Receipts, Trends by week), Budget check and Suggestions. Right: search (press `/`), Group and Month or range, filter chips (All, Has receipt, You paid, Over $100, Daily totals), a colour bar of who paid, and the expense table. A row opens a split wheel with no lines (hover, focus or tap a slice for the name, amount, percent and what they owe), the share list, and See Receipt (the real slip). The address keeps the choices (`?group=1&from=2026-10&to=2026-12`). |
| `/budgets` | `BudgetsPage.jsx` (SCRUM-150) | Personal or group goals for a month, with a progress bar per category, a Set a goal card (group goals are for group admins) and the note that goals never block a purchase |
| `/receipts/:receiptId/edit` | `ReceiptEditPage.jsx` | Edit a saved scanned expense (the person who made it, or a group admin): the same screen as the first review, saved together with `PUT /receipts/{id}/confirmed` |
| `/activity` | `ActivityPage.jsx` | Unchanged since Sprint 7 |
| `/home` (also) | `HomePage.jsx` | See the row above. |
| `/settings` | `SettingsPage.jsx` (SCRUM-38, SCRUM-40) | A "<- Home" link, then three cards: Profile (with photo upload since Dec 6), Password and Notifications. Errors show under the field they belong to. |
| | Profile card | Name and email. Changing the email asks for a verification code first. |
| | Password card | Hidden until "Change password" is pressed. A change logs the user out everywhere, so they log in again. |
| | Notifications card | Four checkboxes for which notifications to get |
| anything else | - | Redirects to `/login` |

**Route guard (SCRUM-39).** `RequireAuth.jsx` is a wrapper that protects the pages inside it (every page except `/login` and `/register`). When one of them opens, it checks with the backend that the user has a valid session, and only then shows the page along with the signed-in top bar and the user's profile.
- Guests get redirected to `/login` with a "Log in to continue." message.
- If a session expires while a page is open, the user is sent to `/login` with "Your session ended. Log in to continue." This happens on the next request the server rejects with a 401, or when they switch back to the browser tab.
- Adding a page that needs a login later? In `App.jsx`, list it with the other protected pages (the group that already holds `/home`, `/settings` and the group pages). It gets the login check automatically.

## Files
| File | What it does |
|---|---|
| `index.html` | The one HTML page. React draws the app into it. |
| `src/main.jsx` | Starts the app and loads the fonts, Bootstrap and `styles.css` |
| `src/App.jsx` | Which page shows at which URL, and which pages need a login |
| `src/pages/` | The pages in the table above |
| `src/components/AppHeader.jsx` | The top bar: logo, app name, and when signed in, the links Home, Groups, Balances, Budgets, Monthly Report and Activity (on a phone: HM, GRP, BAL, BGT, RPT, ACT, with the full name still in the accessible name), the Add expense button, the notifications bell and the account menu |
| `src/components/HomeSummary.jsx`, `RecentActivity.jsx`, `src/lib/useHomeData.js` | The balance cards and the Recent activity column on Home |
| `src/components/ProfilePhoto.jsx` | The round profile picture (uploaded photo, or initials) in the top bar and on Settings |
| `src/pages/ReceiptEditPage.jsx` | see Pages |
| `src/components/NotificationsBell.jsx` | The bell with the unread badge (`GET /notifications/unread-count`, refreshed on load and when the window gets focus), the list, mark one or all read |
| `src/components/report/` | `SplitWheel.jsx` (the wheel without lines, slices with tips), `Collapse.jsx` (the 0.4 s sliding drawer), `OwesPopup.jsx` (the window with a search) |
| `src/lib/reportView.js`, `src/lib/report.js`, `src/lib/months.js` | Report helpers: month and range choices, wheel geometry, who owes what from `/balances`, week trend, budget check |
| `src/lib/receiptAllocation.js` | The server's receipt rounding (`allocate_receipt_amount`) so the cents on the review screen are the cents that are saved |
| `src/lib/receiptBreakdown.js`, `src/lib/receiptExtras.js` | Items subtotal, tax tip and fees, discount and total (built from the parts when the server has no total) for the status card, the review screen and the mini receipt |
| `src/api/analysis.js`, `budgets.js`, `notifications.js` | The Sprint 8 backend calls |
| `src/report.css`, `budgets.css` | The CSS for those pages (the report copies the mockup's values) |
| `src/components/RequireAuth.jsx` | The route guard described above |
| `src/components/` (others) | Logo, text box, email box, password box, the password rules checklist, and for groups: the avatar, boxed messages, the invite-by-email row and the pop-up dialog. Sprint 4 added the invite cards (`PendingInvites.jsx`), the recent expenses card (`RecentExpenses.jsx`), the split rows (`SplitWho.jsx`) and the Default split card (`SplitDefaultPanel.jsx`). |
| `src/lib/splitDefault.js` | Helpers for a group's default split (equal shares, scaling to the people in an expense, checking typed percentages). The default itself is read and saved through the backend. |
| `src/lib/groupHooks.js` | Loads a group's members and finds a group's name for the pages |
| `src/lib/groupTypes.js` | The four group types (roommate, partner, outing, family) and their labels |
| `src/lib/validators.js` | Where the rules for emails, passwords and names are defined. The forms and the password checklist both use them. |
| `src/lib/splits.js` | The split math for Add expense, in whole cents and basis points (33.33% is 3333). Same rules as the backend's split calculator. |
| `src/lib/expenseValidators.js` | The rules for the Add expense title and total |
| `src/lib/balances.js` | Turns the `GET /balances` reply into the rows and totals the Balances page shows. Rows go newest first, using the dates of each person's expenses. |
| `src/components/receipt/PictureViewer.jsx` | The pop-up that shows the receipt picture big. Zoom with the buttons, the + and - keys, or a double click on the spot you want; drag to move around. |
| `src/lib/useOpenSet.js` | Remembers which "Split between N people" rows are open, so one Expand all / Collapse all button can open or close them all |
| `src/lib/people.js` | Short names for people: "Alice R." from a name, or from the start of the email when there is no name. `PersonName.jsx` shows one, and a tap shows the email under it. |
| `src/lib/apiErrors.js` | Turns a failed backend reply into a message for the user |
| `src/lib/initials.js` | The letters shown in the round profile circle |
| `src/components/Avatar.jsx` | The round avatar: two initials ("CH"), one letter for a group or event. The colour comes from the initials, so a person is the same colour everywhere (top bar, lists, split bar). |
| `src/lib/usePageTitle.js` | Sets the browser tab title for each page |
| `src/api/http.js` | The one place that calls `fetch`. It sends the cookie and turns every reply into `{ok, status, data}`. |
| `src/api/auth.js` | Sign-in, account and profile requests as small functions (like `loginUser`). Pages call these functions and never `fetch` directly. |
| `src/api/groups.js` | Group, invitation, member and event requests, the same way. If a backend route changes, update the matching file in `src/api/`. |
| `src/api/expenses.js` | Expense and balance requests as small functions (`createExpense`, `getGroupExpenses`, `getBalances`) |
| `src/styles.css` | Our CSS (dark teal theme). Everything else comes from Bootstrap. |
| `src/addExpense.css`, `balances.css`, `groupExpenses.css`, `invites.css`, `topbar.css` | The CSS for the Sprint 4 screens |
| `vite.config.js` | Dev-server settings, including the `/api` forwarding |
| `tests/` | Automated tests (47 files, 686 tests) for the forms, pages, route guard, validators, `auth.js`, `groups.js`, the group screens, expenses, split math, balances, settle up, receipts, avatars and the default split |

**Groups and default split come from the server.** The group list (`GET /groups`), one group (`GET /groups/{id}`), its events (`GET /groups/{id}/events`) and its default split (`GET` and `PUT /groups/{id}/split-default`) are all real backend routes. Nothing about groups is saved in the browser, so a new computer, browser or profile shows the same groups.

## Backend routes this frontend uses
| Call | Route | Success | Failures the UI handles |
|---|---|---|---|
| `registerUser` | `POST /auth/register` `{email, password}` | 201 | 409 duplicate email, 422 rejected data |
| `loginUser` | `POST /auth/login` `{email, password}` | 200 + `access_token` httpOnly cookie | 401 (same reply for bad email or bad password) |
| `getCurrentUser` | `GET /auth/me` | 200 `{id, email}` | 401 not logged in |
| `logoutUser` | `POST /auth/logout` | 200 | network failure |
| `getProfile` | `GET /profile` | 200 profile | 401 sends the user to login |
| `updateProfile` | `PATCH /profile` (name, photo_url, `notify_*`) | 200 profile | 422 blank or too long name, 401 |
| `requestEmailChange` | `POST /profile/email-change` `{new_email}` | 200 `{message, verification_token}` | 400 same email, 409 already in use, 422 not an email |
| `confirmEmailChange` | `POST /profile/email-change/confirm` `{token}` | 200 | 400 wrong or expired code, 409 |
| `changePassword` | `POST /auth/change-password` `{current_password, new_password}` | 200 (all sessions end) | 400 wrong current password, 422 weak new password |
| `createGroup` | `POST /groups` `{name, group_type}` | 201 group | 422 blank name or bad type, 401 |
| `inviteMember` | `POST /groups/{id}/invitations` `{email}` | 201 `status: pending`, or `registration_required` (nothing sent) | 409 already invited or a member, 403 not a member, 404 |
| `getPendingInvitations` | `GET /groups/invitations/pending` | 200 `[{group_id, group_name, group_type}]` | 401 |
| `acceptInvitation`, `declineInvitation` | `POST /groups/{id}/invitations/accept` and `/decline` | 200 | 404 invitation already gone |
| `getMembers` | `GET /groups/{id}/members` | 200 `[{user_id, email, is_admin}]` (accepted members only) | 403 or 404 not a member |
| `removeMember` | `DELETE /groups/{id}/members/{userId}` (`?confirm=true` after the warning) | 200 | 409 balance warning (asks to confirm) or only admin, 403 not an admin |
| `createEvent` | `POST /events` `{name, group_id, member_ids}` | 201 event | 422 nobody picked or someone outside the group, 403 |
| `createExpense` | `POST /expenses` `{group_id, description, amount, paid_by, participant_ids, split_method, split_values}` | 201 expense with each person's `shares` | 422 a split that does not add up (the server's sentence is shown), 403 not an accepted member |
| `getGroupExpenses` | `GET /groups/{id}/expenses` | 200 `[{id, group_id, description, amount, paid_by, created_at, shares}]`, newest first | 403 not an accepted member |
| `getBalances` | `GET /balances` | 200 `{group_balances, overall_balances, total_net}` (ids and amounts only) | 401 sends the user to login |
| `getGroupAnalysis` | `GET /groups/{id}/analysis?start_month=&end_month=` | 200 totals, categories, months, member and store metrics (zeros for an empty range) | 422 range over 12 months, 403 |
| `getBudget`, `saveGoal` | `GET /groups/{id}/budgets/{month}`, `GET /budgets/me/{month}`, `PUT .../goals/{category}` | 200 goals with progress | 403 (not an admin), 422 and 409 (goal rules) |
| `getNotifications`, `getUnreadCount`, `markNotificationRead`, `markAllNotificationsRead` | `GET /notifications`, `GET /notifications/unread-count`, `PUT /notifications/{id}/read`, `PUT /notifications/read-all` | 200 | 401 |
| `getConfirmedReceipt`, `saveConfirmedReceipt` | `GET` and `PUT /receipts/{id}/confirmed` | 200 | 403 not the creator or an admin, 409 not saved yet |
| `uploadProfilePhoto`, `deleteProfilePhoto` | `POST` and `DELETE /profile/photo`, picture at `GET /profile/photo` | 200 profile | 413 over 2 MB, 422 not a picture |
| `createManualReceipt` (not used by a screen now) | `POST /receipts/manual` (a receipt typed by hand, no picture) | 201 `{id, status: 'read', file_type: 'img'}` | 403 not a member |
| `createExpense` (also) | `category`, `due_date`, `repeats_monthly` | 201 | 422 with the server's sentence |
| `reassignAdmin` | none yet | placeholder | the backend has no route, so Make admin is turned off |

