import { Link } from 'react-router-dom';

// Groups / group name / this page. The current page is text, so it is not a second link to itself.
// group is { id, name }. current is the page name, such as "Group settings".
export default function Breadcrumb({ group, current }) {
  return (
    <nav className="crumb" aria-label="Breadcrumb">
      <ol>
        <li><Link to="/groups">Groups</Link></li>
        <li><Link to={`/groups/${group.id}`} state={{ group }}>{group.name}</Link></li>
        <li aria-current="page">{current}</li>
      </ol>
    </nav>
  );
}
