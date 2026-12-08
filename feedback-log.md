# UI Feedback Log

**Project:** Shared Expense Management Tool (LCMX-Inc.)
**Owner:** Xander (Documentation & Testing)
**Last updated:** 2026-12-08

This file tracks UI feedback from user interviews and the changes we made in response. Each note gets an ID (e.g. MOM-1) so every update can point back to the note that triggered it.

## How to use this file

1. After an interview, fill in the interviewee's Details table and Notes table under Interview Notes. Give each note an ID using the person's prefix.
2. When a note is picked up, fill in its row in that person's Updates table (matching note ID).
3. Link the JIRA ticket (SCRUM-xx) and the PR or commit once the change is made.
4. Update the Summary table so the status is visible at a glance.

## Status values

| Status | Use when |
|---|---|
| Not started | Note is logged but nobody has picked it up yet. |
| In progress | Someone is working on it. |
| Done | Change is merged and the PR / commit is linked. |
| Won't fix | We decided not to change it. Put the reason in the Notes column. |

## Summary

| Interviewee | Prefix | Interview date | Notes | Done | Open |
|---|---|---|---|---|---|
| Xander's Mom | MOM | 11/14 | 4 | 0 | 4 |
| Cole's Dad | DAD | 12/6/26 | 5 | 0 | 2 |
| Interviewee 3 | P3 | | | | |
| Interviewee 4 | P4 | | | | |

## Interview Notes

### 1. Xander's Mom

**Details**

| Field | Entry |
|---|---|
| Name | Xander's Mom |
| Date | 11/14 |
| Interviewed by | Xander |
| Device / browser | Laptop |
| Tasks attempted | All |

**Notes**

| ID | Note | Area |
|---|---|---|
| MOM-1 | Needs better clarity on what the site is for and what should be emphasized. | Landing page / overall messaging |
| MOM-2 | Smaller expenses seem pointless; the space should go to higher-priority things. | Expenses |
| MOM-3 | Add breadcrumbs to help users backtrack. | Navigation |
| MOM-4 | The page hierarchy may need to change across the whole application (related to MOM-3). | Navigation / information architecture |

### 2. Cole's Dad

**Details**

| Field | Entry |
|---|---|
| Name | Brent (Cole's dad) |
| Date | 12/6/26 |
| Interviewed by | Cole |
| Device / browser | Cole's laptop first, then Brent's Samsung Fold7 |
| Tasks attempted | Sign up, log in, unaided navigation, phone layout, receipt upload, Monthly Report |

**Notes**

| ID | Note | Area |
|---|---|---|
| DAD-1 | Sign-up and login were easy, and he liked the password checklist. He then used the laptop on his own and reached every page. He did not find Settings or Log out at first because they sit under the round profile icon. He figured it out after looking. | Navigation |
| DAD-2 | It was not clear that the app is for people in a group tracking shared expenses until he tried to add an expense by hand. There are no solo features. Adding a personal-budget mode would move the app away from what it is. | Messaging |
| DAD-3 | On his phone the site felt compact, and opening the browser on a Samsung Fold7 felt like a small desktop, which he liked. Several pages felt busy. The Monthly Report in particular was "lots of information at once." The desktop report felt right; he would rather open that page on a computer. | Monthly Report / phone |
| DAD-4 | He uploaded a Hy-Vee receipt and liked watching the status update while it was read. The review page already had the store, date, items, and total filled in. His words: "now that's cool." | Receipts |
| DAD-5 | On the laptop the Monthly Report held his interest. He said it was useful because it shows, in one place, who owes what, which he otherwise has to remember or find in a banking app. | Monthly Report |

## Updates

### 1. Xander's Mom

| Note ID | Change made | JIRA | PR / commit | Status | Date | Notes |
|---|---|---|---|---|---|---|
| MOM-1 | | | | Not started | | |
| MOM-2 | | | | Not started | | |
| MOM-3 | | | | Not started | | |
| MOM-4 | | | | Not started | | Decide together with MOM-3 |

### 2. Cole's Dad

| Note ID | Change made | JIRA | PR / commit | Status | Date | Notes |
|---|---|---|---|---|---|---|
| DAD-1 | The profile button shows the word Account on screens wider than a phone, next to the initials. Settings and Log out stay in that menu. | | | In progress | 2026-12-08 | The word is clipped on the one-row phone bar so the phone header does not get busier (DAD-3). Not merged yet, so this stays In progress. |
| DAD-2 | | | | Won't fix | 2026-12-08 | Home already says the money stands across your groups. A personal-budget mode is out of scope. |
| DAD-3 | | | | Not started | | Desktop Monthly Report stays as it is. A quieter phone report is not in this change. |
| DAD-4 | | | | Won't fix | 2026-12-08 | Keep the receipt status updates and the filled-in review. |
| DAD-5 | | | | Won't fix | 2026-12-08 | Keep the desktop Monthly Report. |

### 3. Interviewee 3

| Note ID | Change made | JIRA | PR / commit | Status | Date | Notes |
|---|---|---|---|---|---|---|
| P3-1 | | | | Not started | | |
| P3-2 | | | | Not started | | |
| P3-3 | | | | Not started | | |
| P3-4 | | | | Not started | | |
| P3-5 | | | | Not started | | |

### 4. Interviewee 4

| Note ID | Change made | JIRA | PR / commit | Status | Date | Notes |
|---|---|---|---|---|---|---|
| P4-1 | | | | Not started | | |
| P4-2 | | | | Not started | | |
| P4-3 | | | | Not started | | |
| P4-4 | | | | Not started | | |
| P4-5 | | | | Not started | | |

## Cross-Interview Patterns

When two or more people say the same thing, log it here. Repeated feedback should get bumped up in priority.

| Theme | Note IDs | Takeaway |
|---|---|---|
| Navigation / hierarchy | MOM-3, MOM-4, DAD-1 | People lose their place, or cannot find Settings and Log out, when the control is not written on the screen. |
