import { useEffect, useLayoutEffect, useRef, useState } from 'react';

// The sliding drawer from the mockup (row details and the Views panels).
// Opening: the height grows from 0 to the content's height over 0.4 s (cubic-bezier .22,.8,.25,1) while the
// inner content slides down from above. Closing is the same backwards. All of the timing lives in report.css
// (.dr and .det). People who ask for less motion get the finished state straight away (the CSS removes the
// transition, and this code skips the height steps).
//
//   open      true shows the drawer
//   id        id for aria-controls on the button that opens it
//   className extra class on the outer box ("vdraw" for the Views panels)
//   inner     class of the sliding inner box ("det" for rows, "vdi" for the Views panels)
// The content is only built once the drawer has been opened for the first time, and it is made inert while closed
// so Tab and screen readers skip it.
export default function Collapse({ open, id, className = 'drawer', inner = 'det', children }) {
  const box = useRef(null);
  const first = useRef(true);
  const [everOpen, setEverOpen] = useState(open);
  if (open && !everOpen) setEverOpen(true);

  useLayoutEffect(() => {
    const el = box.current;
    if (!el) return undefined;
    el.inert = !open;
    if (first.current) {
      first.current = false;
      return undefined;
    }
    const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduced) {
      el.style.height = '';
      return undefined;
    }
    // After the slide, hand the height back to the stylesheet (auto when open, 0 when closed).
    const finish = (e) => {
      if (e.target !== el || e.propertyName !== 'height') return;
      el.style.height = '';
      el.removeEventListener('transitionend', finish);
    };
    el.addEventListener('transitionend', finish);
    if (open) {
      el.style.height = '0px';
      void el.offsetHeight; // lets the browser see 0 before it grows
      el.style.height = `${el.scrollHeight}px`;
    } else {
      el.style.height = `${el.scrollHeight}px`;
      void el.offsetHeight;
      el.style.height = '0px';
    }
    return () => el.removeEventListener('transitionend', finish);
  }, [open]);

  // Safety net: if the slide never reports its end (a hidden tab, for example), the stylesheet takes over again.
  useEffect(() => {
    const el = box.current;
    if (!el) return undefined;
    const timer = setTimeout(() => {
      el.style.height = '';
    }, 600);
    return () => clearTimeout(timer);
  }, [open]);

  return (
    <div className={`${className}${open ? ' o' : ''}`} id={id}>
      <div className="dr" ref={box}>
        <div className={inner}>{everOpen ? children : null}</div>
      </div>
    </div>
  );
}
