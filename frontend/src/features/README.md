# Frontend feature modules
- `auth/AuthPanel.tsx`: sign-in and student registration UI. Parent app owns token/session state.
- `admin/AdminDashboard.tsx`: role-protected admin metrics and user overview.
Integrate these components into the main application shell. Keep access tokens in memory or a secure
HttpOnly-cookie session in a production deployment; do not persist bearer tokens in localStorage.
