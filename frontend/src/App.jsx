import { lazy, Suspense } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage.jsx';
import RegisterPage from './pages/RegisterPage.jsx';
import HomePage from './pages/HomePage.jsx';
import SettingsPage from './pages/SettingsPage.jsx';
import GroupsPage from './pages/GroupsPage.jsx';
import CreateGroupPage from './pages/CreateGroupPage.jsx';
import GroupPage from './pages/GroupPage.jsx';
import GroupSettingsPage from './pages/GroupSettingsPage.jsx';
import CreateEventPage from './pages/CreateEventPage.jsx';
import AddExpensePage from './pages/AddExpensePage.jsx';
import BalancesPage from './pages/BalancesPage.jsx';
import ReceiptUploadPage from './pages/ReceiptUploadPage.jsx';
import ReceiptStatusPage from './pages/ReceiptStatusPage.jsx';
import ReceiptReviewPage from './pages/ReceiptReviewPage.jsx';
import ReceiptEditPage from './pages/ReceiptEditPage.jsx';
import ActivityPage from './pages/ActivityPage.jsx';
import ReportPage from './pages/ReportPage.jsx';
import BudgetsPage from './pages/BudgetsPage.jsx';
import AdminLoginPage from './pages/AdminLoginPage.jsx';
import AdminDashboardPage from './pages/AdminDashboardPage.jsx';
import AdminDeniedPage from './pages/AdminDeniedPage.jsx';
import RequireAuth from './components/RequireAuth.jsx';

// Preview page with sample data. Dev only, not in the production build.
const DevReceiptPreview = import.meta.env.DEV ? lazy(() => import('./pages/DevReceiptPreview.jsx')) : null;
const DevSprint7Preview = import.meta.env.DEV ? lazy(() => import('./pages/DevSprint7Preview.jsx')) : null;

// Maps each URL to its page. Unknown URLs go to the login page.
export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/admin/login" element={<AdminLoginPage />} />
      <Route path="/admin/denied" element={<AdminDeniedPage />} />
      <Route path="/admin" element={<AdminDashboardPage />} />
      {/* Pages that need a login: RequireAuth checks the session and shows the top bar. */}
      <Route element={<RequireAuth />}>
        <Route path="/home" element={<HomePage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/groups" element={<GroupsPage />} />
        <Route path="/groups/new" element={<CreateGroupPage />} />
        <Route path="/groups/:groupId" element={<GroupPage />} />
        <Route path="/groups/:groupId/settings" element={<GroupSettingsPage />} />
        <Route path="/groups/:groupId/events/new" element={<CreateEventPage />} />
        <Route path="/expenses/new" element={<AddExpensePage />} />
        <Route path="/groups/:groupId/expenses/new" element={<AddExpensePage />} />
        <Route path="/balances" element={<BalancesPage />} />
        <Route path="/activity" element={<ActivityPage />} />
        <Route path="/report" element={<ReportPage />} />
        <Route path="/budgets" element={<BudgetsPage />} />
        <Route path="/receipts/new" element={<ReceiptUploadPage />} />
        <Route path="/receipts/:receiptId" element={<ReceiptStatusPage />} />
        <Route path="/receipts/:receiptId/review" element={<ReceiptReviewPage />} />
        <Route path="/receipts/:receiptId/edit" element={<ReceiptEditPage />} />
        {DevReceiptPreview && (
          <Route path="/dev/receipt-preview" element={<Suspense fallback={null}><DevReceiptPreview /></Suspense>} />
        )}
        {DevSprint7Preview && (
          <Route path="/dev/sprint7-preview" element={<Suspense fallback={null}><DevSprint7Preview /></Suspense>} />
        )}
      </Route>
      {/* replace: keeps the unknown URL out of the browser history so Back does not return to it. */}
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}
