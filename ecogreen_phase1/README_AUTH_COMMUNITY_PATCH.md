# EcoGreen: Authentication + SQLite Community Patch

This patch is based on the uploaded `My Ecogreen` project. It keeps Flask 3 as the only direct Python dependency. SQLite (`sqlite3`) is included with Python, and Werkzeug password hashing is already included with Flask.

## Files to replace

- `app.py`
- `config.py`
- `templates/base.html`
- `templates/login.html`
- `templates/signup.html`
- `templates/community.html`
- `templates/settings.html`
- `static/js/community.js`
- `static/js/settings.js`
- `static/css/community.css`
- `static/css/signup.css`
- `static/css/style.css`
- `.gitignore`

## New files

- `database.py`
- `tests/test_auth_community.py`
- `static/uploads/community/.gitkeep`

## What this adds

- SQLite user accounts with unique email addresses and securely hashed passwords.
- Working signup, login and logout routes.
- Session-protected main pages.
- Per-user name, email and EcoPoints balance shown on the main pages. New accounts start with 0 EcoPoints.
- SQLite-backed Community posts, comments and likes.
- A user can have one like per post at a time; pressing Like again removes that user's like.
- Optional Community image uploads (JPG, JPEG, PNG, WEBP, GIF; maximum request size 5 MB).
- Server-side Settings feedback storage.
- CSRF checks for POST requests.
- The original four Community demo posts are seeded into a new database once, to preserve the existing feed design.

## Install

1. Back up your current project folder first.
2. Extract this patch and copy its files into the matching project folders, replacing only the listed files.
3. Do not copy a database file from this patch. The app creates `instance/ecogreen.sqlite3` automatically on first run.
4. Activate your existing virtual environment and confirm Flask 3 is installed:

   ```powershell
   python -m pip show Flask
   ```

5. Run:

   ```powershell
   python app.py
   ```

6. Open `http://127.0.0.1:5000/signup`, create an account, and test the app.

## Test checklist

- Sign up with a new email; confirm the browser redirects to Home.
- Confirm the name in the header matches the account name.
- Confirm the new account balance starts at 0 on Home and Convert.
- Log out from Settings; confirm protected pages return to Login.
- Log back in using the same email and password.
- Create a Community post, refresh, and confirm it remains.
- Like a post, refresh, and confirm the count and liked state remain.
- Unlike the post and refresh; confirm the change remains.
- Add a comment, refresh, and confirm it remains with the correct author.
- Submit Settings feedback and confirm the success message.

## Important limitations

This is a local MVP backend, not a production-ready public authentication service yet. Before public deployment, set a strong random `SECRET_KEY` environment variable, enable secure cookies over HTTPS (`SESSION_COOKIE_SECURE=1`), add login rate limiting and email verification/password reset, and configure persistent file storage for uploaded photos. The remaining dashboard journey metrics, rewards, notifications and leaderboard entries are still demo data; only the displayed account balance and Community/authentication/feedback parts are connected to SQLite here.
