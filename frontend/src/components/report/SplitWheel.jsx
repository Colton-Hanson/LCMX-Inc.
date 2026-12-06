import { useEffect, useRef, useState } from 'react';
import { WHEEL, wheelSlices } from '../../lib/reportView.js';
import { formatCents } from '../../lib/money.js';

// The split wheel from the mockup: one slice per person, in their colour, with the percent written inside the slice
// when it fits. The one change from the mockup: NO leader lines and NO labels around the outside. Instead every
// slice can be hovered, focused with Tab, or touched (a finger on the wheel, even dragged across it, shows the tip at
// once, with no tap needed), and then a small tip says who it is, their share, their percent
// and what they owe. The same numbers are also in the plain list next to the wheel, for screen readers.
//
//   people   [{ id, name, color, cents, owes }]   owes = text for the tip, like "Owes Maya $2.53" (or "Paid the whole bill")
//   total    total of the expense in cents
//   summary  one sentence for screen readers
//   onHover  called with a person id (or null) so the list beside the wheel can highlight the same person
export default function SplitWheel({ people, total, summary, onHover }) {
  const [tip, setTip] = useState(null); // { id, x, y } in screen pixels
  const slices = wheelSlices(people);
  const byId = new Map(people.map((p) => [p.id, p]));

  const show = (id, x, y) => {
    setTip({ id, x, y });
    onHover?.(id);
  };
  const hide = () => {
    setTip(null);
    onHover?.(null);
  };
  const lastTouch = useRef(0); // phones send mouse events after a touch, and those must not move the tip
  const touchTip = useRef(false); // true while the tip came from a finger, so it sits above the fingertip
  const wrapRef = useRef(null);

  // Touching anywhere outside the wheel puts the tip away.
  useEffect(() => {
    const away = (e) => {
      if (!wrapRef.current?.contains(e.target)) hide();
    };
    document.addEventListener('pointerdown', away);
    return () => document.removeEventListener('pointerdown', away);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // A finger (or pen) shows the slice under it, and follows it as it moves. Mouse hover is handled on each slice.
  const touchAt = (e) => {
    if (e.pointerType === 'mouse') return;
    touchTip.current = true;
    lastTouch.current = Date.now();
    const el = document.elementFromPoint(e.clientX, e.clientY);
    const id = el?.getAttribute?.('data-slice');
    if (id) show(Number(id), e.clientX, e.clientY);
    else hide();
  };
  const shown = tip ? byId.get(tip.id) : null;
  const shownSlice = tip ? slices.find((s) => s.id === tip.id) : null;

  return (
    <div className="wheel-wrap" ref={wrapRef}>
      <svg className="wheel" viewBox={`0 0 ${WHEEL.VIEW} ${WHEEL.VIEW}`} role="group" aria-label={summary} onPointerDown={touchAt} onPointerMove={touchAt}>
        {slices.map((s) => {
          const person = byId.get(s.id);
          const label = `${person.name}: ${formatCents(s.cents)}, ${s.text}. ${person.owes}`;
          const common = {
            className: `wheel-slice${tip?.id === s.id ? ' is-on' : ''}`,
            fill: person.color,
            stroke: '#000',
            strokeWidth: 3,
            strokeLinejoin: 'round',
            'data-slice': s.id,
            tabIndex: 0,
            role: 'img',
            'aria-label': label,
            onMouseEnter: (e) => { if (Date.now() - lastTouch.current < 700) return; touchTip.current = false; show(s.id, e.clientX, e.clientY); },
            onMouseMove: (e) => { if (touchTip.current || Date.now() - lastTouch.current < 700) return; show(s.id, e.clientX, e.clientY); },
            onMouseLeave: hide,
            onFocus: (e) => {
              const box = e.currentTarget.getBoundingClientRect();
              show(s.id, box.left + box.width / 2, box.top + box.height / 2);
            },
            onBlur: hide,
            onKeyDown: (e) => {
              if (e.key === 'Escape') hide();
            },
          };
          return s.whole ? (
            <circle key={s.id} cx={WHEEL.CENTER} cy={WHEEL.CENTER} r={WHEEL.RADIUS} {...common} />
          ) : (
            <path key={s.id} d={s.d} {...common} />
          );
        })}
        {/* The outer ring, like the mockup. */}
        <circle cx={WHEEL.CENTER} cy={WHEEL.CENTER} r="48.5" fill="none" stroke="#000" strokeWidth="3" style={{ pointerEvents: 'none' }} />
        {slices.filter((s) => s.fits).map((s) => (
          <text key={s.id} x={s.labelX.toFixed(2)} y={s.labelY.toFixed(2)} textAnchor="middle" dominantBaseline="central" fontSize={s.fontUnits.toFixed(2)} fontWeight="700" fill="#0b1014" style={{ pointerEvents: 'none' }} aria-hidden="true">
            {s.text}
          </text>
        ))}
      </svg>
      {shown && shownSlice && (
        <div
          className={`rp-tip${touchTip.current ? ' rp-tip--touch' : ''}`}
          role="status"
          style={touchTip.current ? { left: Math.min(Math.max(tip.x, 130), window.innerWidth - 130), top: tip.y - 28 } : { left: tip.x + 14, top: tip.y + 14 }}
        >
          <b>{shown.name}</b> · {formatCents(shown.cents)} · {shownSlice.text}
          <div className="m">{shown.owes}</div>
          <div className="m">of {formatCents(total)}</div>
        </div>
      )}
    </div>
  );
}
