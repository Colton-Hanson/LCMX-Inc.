import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import AppHeader from '../components/AppHeader.jsx';
import EmailField from '../components/EmailField.jsx';
import PasswordField from '../components/PasswordField.jsx';
import { adminLogin } from '../api/admin.js';
import { usePageTitle } from '../lib/usePageTitle.js';

// Same wording as the customer login so a failure does not reveal that this page is only for staff.
const GENERIC_FAILURE = 'That email and password combination didn’t work. Check your details, or register for a new account.';

export default function AdminLoginPage() {
  usePageTitle('Admin login');
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    if (!email.trim() || !password) {
      setError('Enter your email and password.');
      return;
    }
    setSubmitting(true);
    const result = await adminLogin({ email, password });
    setSubmitting(false);
    if (result.ok) {
      navigate('/admin');
    } else if (result.network) {
      setError('We couldn’t reach the server. Check your connection and try again.');
    } else {
      setError(GENERIC_FAILURE);
    }
  }

  return (
    <>
      <AppHeader />
      <main className="page-main d-flex align-items-center justify-content-center p-3">
        <section className="card auth-card w-100" aria-labelledby="admin-login-title">
          <div className="card-body p-4">
            <h1 id="admin-login-title" className="h3 mb-1">Admin login</h1>
            <p className="subtitle text-body-secondary mb-4">Commerce Bank staff only.</p>
            <form onSubmit={handleSubmit} noValidate>
              <EmailField value={email} onChange={setEmail} autoComplete="username" />
              <PasswordField label="Password" value={password} onChange={setPassword} autoComplete="current-password" />
              <p className="error form-error text-danger small mt-2" role="alert">{error}</p>
              <button type="submit" className="btn btn-primary btn-lg w-100" disabled={submitting}>
                {submitting ? 'Logging in…' : 'Log in'}
              </button>
            </form>
          </div>
        </section>
      </main>
    </>
  );
}
