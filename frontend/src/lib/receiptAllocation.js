// How a scanned receipt's total is turned into each person's share. This copies the server's math
// (backend/app/services/receipt_amounts.py, allocate_receipt_amount) so the cents shown on the review screen are the
// cents the server saves:
//
//   1. The expense amount = receipt total x (what was assigned) / (all items), rounded half up to the cent.
//   2. Each person's share = amount x (their item shares) / (what was assigned), rounded DOWN to the cent.
//   3. The cents left over after step 2 go one each to the creator first, then to the others by user id.
//
// Everything is whole cents. BigInt is used inside because total x assigned can pass what a normal number holds exactly.

// Splits one item evenly in cents between ids. The creator is put first, so any leftover cents go to the creator,
// then to the others in the order given (the server does the same for an even split sent as member_ids).
export function splitItemEvenly(cents, ids, creatorId) {
  if (ids.length === 0) return {};
  const order = ids.includes(creatorId) ? [creatorId, ...ids.filter((id) => id !== creatorId)] : [...ids];
  const base = Math.floor(cents / order.length);
  const leftover = cents - base * order.length;
  return Object.fromEntries(order.map((id, index) => [id, base + (index < leftover ? 1 : 0)]));
}

const roundHalfUp = (numerator, denominator) => (2n * numerator + denominator) / (2n * denominator);

// totalCents          the full receipt total (what the server calls receipt.total)
// itemSubtotalCents   all items on the receipt added up, assigned or not
// itemShares          { userId: cents } what each person has from the items assigned to them
// creatorId           who gets the leftover cents first (the person saving the receipt)
// Returns { amount, shares: { userId: cents }, leftoverIds } where leftoverIds are the people who got a leftover cent.
export function allocateReceiptAmount({ totalCents, itemSubtotalCents, itemShares, creatorId }) {
  const included = Object.values(itemShares).reduce((sum, c) => sum + c, 0);
  if (itemSubtotalCents <= 0 || included <= 0) return { amount: 0, shares: {}, leftoverIds: [] };
  const amount = roundHalfUp(BigInt(totalCents) * BigInt(included), BigInt(itemSubtotalCents));
  const shares = {};
  Object.entries(itemShares).forEach(([id, cents]) => {
    shares[id] = Number((amount * BigInt(cents)) / BigInt(included));
  });
  const amountNumber = Number(amount);
  let remainder = amountNumber - Object.values(shares).reduce((sum, c) => sum + c, 0);
  const priority = Object.keys(shares).sort((a, b) => (Number(a) === creatorId ? -1 : 0) - (Number(b) === creatorId ? -1 : 0) || Number(a) - Number(b));
  const leftoverIds = [];
  for (const id of priority) {
    if (remainder <= 0) break;
    shares[id] += 1;
    leftoverIds.push(Number(id));
    remainder -= 1;
  }
  return { amount: amountNumber, shares, leftoverIds };
}
