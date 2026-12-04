import { Link } from 'react-router-dom';
import AppHeader from '../components/AppHeader.jsx';
import { usePageTitle } from '../lib/usePageTitle.js';

// Shown when a customer opens an admin page, or a site admin opens a customer's data in the browser.
export default function AdminDeniedPage() {
  usePageTitle('Access denied');
  return (
    <>
      <AppHeader />
      <main className="page-wrap page-wrap--narrow">
        <h1>Access denied</h1>
        <p className="text-body-secondary">That page is outside what this account is allowed to open. The attempt was recorded.</p>
        <p className="mb-0"><Link to="/home">Back to Home</Link></p>
      </main>
    </>
  );
}
