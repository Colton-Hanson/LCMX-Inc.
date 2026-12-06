import '../../sprint7.css';

// The small receipt slip, drawn from the data (not a photo).
//   lines  [{ key, label, amount }]
//   extras [{ key, label, amount }] subtotal, tax, tip, fees and discount rows (optional)
//   total  "46.40"
export default function MiniReceipt({ store, location, date, lines, extras = [], total }) {
  const count = lines.length;
  const label = `Receipt: ${store || 'no store name'}${date ? `, ${date}` : ''}, ${count} ${count === 1 ? 'item' : 'items'}, total ${total}`;
  const scrolls = count > 10;
  return (
    <div className="slip" role="group" aria-label={label}>
      <div className="sl-h">
        <span className="sl-l">{(store || 'Receipt').toUpperCase()}</span>
        {location && <span className="sl-a">{location}</span>}
        {date && <span className="sl-d">{date}</span>}
      </div>
      <div className="sl-b" tabIndex={scrolls ? 0 : undefined} role={scrolls ? 'group' : undefined} aria-label={scrolls ? 'Receipt items, scrolls' : undefined}>
        {lines.map((line) => (
          <div key={line.key}>
            <span className="sl-n">{line.label}</span>
            <span>{line.amount}</span>
          </div>
        ))}
      </div>
      {extras.length > 0 && (
        <div className="sl-x">
          {extras.map((line) => (
            <div key={line.key}>
              <span>{line.label}</span>
              <span>{line.amount}</span>
            </div>
          ))}
        </div>
      )}
      <div className="sl-t">
        <span>TOTAL</span>
        <span>{total}</span>
      </div>
    </div>
  );
}
