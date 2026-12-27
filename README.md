# Nitesh Verma Portfolio

Responsive React portfolio with a FastAPI/PostgreSQL API and a private content
management page.

## Run with Docker

1. Start Docker Desktop and wait for its engine to be ready.
2. In the project root, copy `.env.example` to `.env` only if you do not
   already have an `.env` file. If you already have one, keep it and add these
   admin settings to it. Replace the sample PostgreSQL password as well:

   ```dotenv
   ADMIN_USERNAME=choose-your-own-username
   ADMIN_PASSWORD=choose-a-unique-password-at-least-12-characters-long
   ADMIN_SESSION_SECRET=paste-a-random-secret-here
   ADMIN_COOKIE_SECURE=false
   ```

   Generate a session secret with:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

   Keep `.env` private and do not commit or share it.
3. From the project root, run:

   ```powershell
   docker compose up --build
   ```

4. Open the public site at `http://localhost:3000`. Open the private editor at
   `http://localhost:3000/admin` and sign in with the username and password
   from `.env`.

The admin editor can create, update, and delete projects, experience entries,
and skills. Those changes are saved in PostgreSQL and shown on the public
portfolio. Admin APIs require a signed, HTTP-only session cookie; sign-in also
has request-origin validation and a login-attempt limit. Admin credentials are
not built into the app. If they are not configured, sign-in is disabled.

For a public HTTPS deployment, use a unique secret and set
`ADMIN_COOKIE_SECURE=true`. Do not expose the site over plain HTTP with real
admin credentials.

## Run locally without Docker

Install/start PostgreSQL and create the configured database. In one PowerShell
window:

```powershell
cd "backend\services\portfolio-service"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL = "postgresql+psycopg://portfolio:YOUR_PASSWORD@localhost:5432/portfolio"
$env:ADMIN_USERNAME = "your-username"
$env:ADMIN_PASSWORD = "your-unique-password-at-least-12-characters"
$env:ADMIN_SESSION_SECRET = (python -c "import secrets; print(secrets.token_urlsafe(48))")
uvicorn app.main:app --reload
```

In another PowerShell window:

```powershell
cd "frontend"
npm install
npm run dev
```

Open `http://localhost:5173`; the admin editor is at `/admin`. The Vite server
proxies `/api` requests to the local API at port 8000.

## API

- `GET /api/health`
- `GET /api/projects`, `/api/experience`, `/api/skills`
- `POST /api/contact`
- Admin session and content-management endpoints are under `/api/admin` and
  require a valid admin session.
- API documentation is available at `/docs` on the API service.
