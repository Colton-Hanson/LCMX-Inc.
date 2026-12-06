import { Link } from 'react-router-dom';
import { formatCents } from '../lib/money.js';
import { monthLabel } from '../lib/report.js';
import '../homeSummary.css';

// The three cards at the top of Home (from the mockup): what people owe you, what you owe, and your share of this
// month's spending. The first two open Balances, the third opens the Monthly Report for this month.
// The numbers come from useHomeData (GET /balances and GET /groups/{id}/analysis). If they could not be loaded the
// cards are left out; the rest of Home still works.
export default function HomeSummary({ data }) {
  if (data.status !== 'ready') return null;
  const { built, mine, total, month } = data;

  // Who owes you (distinct people) and who you owe, by name.
  const peopleWhoOwe = new Set(built.owedToYou.map((r) => r.userId)).size;
  const owedNames = [];
  built.youOwe.forEach((r) => {
    if (!owedNames.includes(r.name)) owedNames.push(r.name);
  });
  const joinNames = (list) => (list.length <= 1 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list[list.length - 1]}`);
  const shown = owedNames.slice(0, 3);
  const more = owedNames.length - shown.length;

  return (
    <section className="home-cards" aria-label="Where the money stands">
      <Link className="home-card" to="/balances">
        <span className="home-card-label">Owed to you</span>
        <span className="home-card-value pos">{built.owedTotal > 0 ? `+${formatCents(built.owedTotal)}` : formatCents(0)}</span>
        <span className="home-card-sub">
          {peopleWhoOwe === 0 ? 'Nobody owes you right now' : `${peopleWhoOwe} ${peopleWhoOwe === 1 ? 'person owes' : 'people owe'} you across your groups`}
        </span>
      </Link>
      <Link className="home-card" to="/balances">
        <span className="home-card-label">You owe</span>
        <span className="home-card-value neg">{built.oweTotal > 0 ? `−${formatCents(built.oweTotal)}` : formatCents(0)}</span>
        <span className="home-card-sub">
          {owedNames.length === 0 ? 'You don’t owe anyone right now' : `You owe ${joinNames(shown)}${more > 0 ? ` and ${more} more` : ''}`}
        </span>
      </Link>
      <Link className="home-card" to={`/report?from=${month}&to=${month}`}>
        <span className="home-card-label">{monthLabel(month).split(' ')[0]} so far</span>
        <span className="home-card-value">{formatCents(mine)}</span>
        <span className="home-card-sub">your share of {formatCents(total)} shared</span>
      </Link>
    </section>
  );
}
