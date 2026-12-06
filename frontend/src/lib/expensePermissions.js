// Who may edit or delete an expense. The server sends can_edit and can_delete on each expense:
// edit = a group admin or the person who added a typed expense; delete = a group admin.
// Older rows without the flags fall back to admin-only.
export const PAYER_AND_CREATOR_MAY_CHANGE = false;

export function canChangeExpense({ expense, myId, isAdmin = false }) {
  if (!expense || myId == null) return false;
  if (typeof expense.can_edit === 'boolean') return expense.can_edit;
  return Boolean(isAdmin);
}

export function canDeleteExpense({ expense, myId, isAdmin = false }) {
  if (!expense || myId == null) return false;
  if (typeof expense.can_delete === 'boolean') return expense.can_delete;
  return Boolean(isAdmin);
}

// The line shown to people who can't change an expense.
export const CHANGE_RULE_TEXT = 'Only the person who added this expense or a group admin can change it.';

// Where "Edit" goes for an expense. A typed expense opens the normal expense form. A scanned one (it has a receipt_id)
// opens the receipt editor, because the server refuses the normal form for it (409): its items and total live on the
// receipt. Returns [path, router state].
export function editTarget(expense, group) {
  if (expense.receipt_id != null) return [`/receipts/${expense.receipt_id}/edit`, { group, expense }];
  return [`/groups/${expense.group_id ?? group.id}/expenses/new`, { group, edit: expense }];
}
