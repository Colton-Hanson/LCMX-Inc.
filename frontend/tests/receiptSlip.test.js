// Tests for the saved receipt slip math.
import { receiptSlip } from '../src/lib/receiptExtras.js';

describe('receiptSlip', () => {
  it('lists tax and uses the server total', () => {
    const slip = receiptSlip({ subtotal: '10.00', tax: '0.80', total: '10.80', items: [{ id: 1, name: 'Milk', quantity: 1, line_total: '10.00' }] });
    expect(slip.extras.map((x) => x.label)).toEqual(['SUBTOTAL', 'TAX']);
    expect(slip.total).toBe('10.80');
  });

  it('works out the total from the parts when the server total is empty', () => {
    const slip = receiptSlip({ subtotal: null, tax: '1.00', tip: '2.00', discount: '0.50', total: null, items: [{ id: 1, name: 'A', quantity: 2, line_total: '10.00' }] });
    expect(slip.total).toBe('12.50');
    expect(slip.lines[0].label).toBe('2 x A');
    expect(slip.extras.find((x) => x.label === 'DISCOUNT').amount).toBe('-0.50');
  });

  it('shows no extra rows when there are no charges', () => {
    const slip = receiptSlip({ total: '5.00', items: [{ id: 1, name: 'B', quantity: 1, line_total: '5.00' }] });
    expect(slip.extras).toEqual([]);
  });
});
