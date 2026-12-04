# Sprint 8 admin API

The admin is a separate account in `admin_users`, not a group administrator or
customer with a role. The server uses `admin_sessions` for admin tokens. The
browser uses the existing `access_token` HttpOnly cookie, so logging in as an
admin replaces the customer cookie. No customer route accepts an admin token.

After migrating, create the first admin from backend/:

```sh
python -m scripts.make_site_admin staff@example.com
```

Enter a new password at the prompt (same strength requirements as registration).
No normal user registration is required. Old `site_admins` entries no longer
provide admin access; they and their old logs are retained, not copied into the
new account table. Never commit passwords.

| Method | Path | Request / response |
|---|---|---|
| POST | `/admin/login` | `{email,password}`; same login success envelope, generic 401 on failure |
| GET | `/admin/me` | Admin identity; use this instead of `/auth/me` |
| GET | `/admin/summary` | Existing aggregate count response |
| GET | `/admin/access-log` | Latest 100 denied attempts, route family, method, reason, timestamp; `actor_id` is admin ID or null, never customer ID |
| GET | `/admin/users` | Admin accounts only: id, email, name, is_active |
| POST | `/admin/users` | `{email,password}`; create a new separate admin, 201 |
| DELETE | `/admin/users/{id}` | Deactivate admin and revoke their sessions; last active admin protected |
| POST | `/admin/logout` | Revoke admin session and clear cookie; `/auth/logout` also works for compatibility |

Access logs intentionally redact customer resource IDs. Old log rows count in
summary but aren't displayed in the new feed. No private user data is returned.
Revoked admin email addresses cannot be reused through the grant endpoint; use a
new account. The dashboard's `flagged_issues` remains a placeholder (0), and
uptime is process uptime. Existing HTTPS and cookie configuration still apply.
