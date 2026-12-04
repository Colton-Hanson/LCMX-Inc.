import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import AppHeader from '../components/AppHeader.jsx';
import Message from '../components/Message.jsx';
import { getAdminSummary } from '../api/admin.js';
import { usePageTitle } from '../lib/usePageTitle.js';

function formatUptime(seconds) {
  const whole = Number(seconds) || 0;
  const hours = Math.floor(whole / 3600);
  const minutes = Math.floor((whole % 3600) / 60);
  return `${hours}h ${minutes}m`;
}

// Four site-level counts, in the order the spec names them. No person or group is on this page.
const COUNTS = [
  { key: 'uptime_seconds', label: 'Uptime', format: formatUptime },
  { key: 'denied_attempts', label: 'Error log' },
  { key: 'total_users', label: 'Total users' },
  { key: 'flagged_issues', label: 'Flagged issues' },
];

export default function AdminDashboardPage() {
  usePageTitle('Admin dashboard');
  const navigate = useNavigate();
  const [status, setStatus] = useState('loading');
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    let cancelled = false;
    getAdminSummary().then((res) => {
      if (cancelled) return;
      if (res.status === 401) {
        navigate('/admin/login', { replace: true });
        return;
      }
      if (res.status === 403) {
        navigate('/admin/denied', { replace: true });
        return;
      }
      if (!res.ok) {
        setStatus('error');
        return;
      }
      setSummary(res.data);
      setStatus('ready');
    });
    return () => {
      cancelled = true;
    };
  }, [navigate]);

  return (
    <>
      <AppHeader />
      <main className="page-wrap">
        <div>
          <h1>Dashboard</h1>
          <p className="text-body-secondary mt-1 mb-0">Site-level counts only. No customer data.</p>
        </div>
        {status === 'loading' && <p role="status">Loading the dashboard…</p>}
        {status === 'error' && (
          <Message kind="error" alert>We couldn’t load the dashboard. Check your connection and try again.</Message>
        )}
        {status === 'ready' && summary && (
          <section className="panel" aria-label="Site counts">
            <ul className="list-unstyled m-0 row-list">
              {COUNTS.map((item) => (
                <li key={item.key}>
                  <div className="row-item">
                    <span className="row-grow">{item.label}</span>
                    <span className="row-title">{item.format ? item.format(summary[item.key]) : summary[item.key]}</span>
                  </div>
                </li>
              ))}
            </ul>
          </section>
        )}
      </main>
    </>
  );
}
