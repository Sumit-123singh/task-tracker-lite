# Task Tracker Lite

A small full-stack app: user authentication, role-based access (Admin / Normal User),
admin-managed categories, per-user task management with a due-date status lock, and
an admin dashboard with filters. Built with **FastAPI** (MVC structure), **PostgreSQL**,
JWT auth, and a basic server-rendered HTML/CSS frontend (Jinja2, no framework).

## Demo video
https://drive.google.com/file/d/1UWASXmtnGJvqBPPIf40cwR0ivBWxl447/view?usp=drive_link

## Tech stack
- **Backend:** FastAPI, SQLAlchemy, Pydantic
- **Database:** PostgreSQL
- **Auth:** JWT (python-jose) + bcrypt password hashing (passlib), sent both as a
  Bearer token (for API clients) and an httponly cookie (for the HTML pages)
- **Frontend:** Jinja2 templates + plain HTML/CSS/vanilla JS (fetch calls to the
  JSON API)
- **Containerization:** Docker + Docker Compose

## Project structure (MVC)
```
app/
  models/       # M - SQLAlchemy ORM models (User, Category, Task, RevokedToken)
  schemas/      # Pydantic request/response DTOs
  controllers/  # C - business logic (auth, category, task, admin)
  routes/       # C/V wiring - FastAPI routers (API + the HTML "views")
  templates/    # V - Jinja2 HTML templates (login, register, tasks, categories, admin)
  static/       # V - CSS
  core/         # security (hashing/JWT) and auth dependencies
  database.py   # engine/session
  config.py     # settings from .env
  main.py       # app entrypoint
scripts/
  create_admin.py  # provisions/promotes an admin user
```

## Roles
- **Admin:** full CRUD on categories, plus a dashboard of every user's tasks with filters.
- **Normal user:** manages their own tasks only, and can pick from admin-created
  categories when creating/editing a task, but cannot create/edit/delete categories.

New self-registrations are always created as normal users. Create your first admin
with the `scripts/create_admin.py` helper (see below) — this mirrors how most
real systems provision admins (not via public self-signup).

## Business rule: status lock after due date
A task's `status` can be changed freely up until its `due_date`. Once the due date
has passed, any attempt to change the status returns `400 Bad Request`. Other
fields (title, description, due date, category) can still be edited at any time.

## Running with Docker (single command)

1. Copy the example env file and adjust values if you like:
   ```bash
   cp .env.example .env
   ```
2. Start everything:
   ```bash
   docker compose up --build
   ```
   This starts Postgres and the FastAPI backend together. The backend creates its
   tables automatically on startup.
3. Open the app:
   - Web UI: http://localhost:8000/
   - Interactive API docs (Swagger): http://localhost:8000/docs
4. Create an admin user (in a second terminal, while containers are running):
   ```bash
   docker compose exec backend python scripts/create_admin.py "Admin Name" admin@example.com StrongPass123
   ```
   Log in with that email/password at http://localhost:8000/login to reach
   `/categories` and `/admin`.

Everything (DB credentials, ports, secret key) is configured via `.env` — see
`.env.example` for the full list of variables.

## Running locally without Docker (optional)
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# point DATABASE_URL in .env at a local Postgres instance, then:
uvicorn app.main:app --reload
```

## Key API endpoints
| Method | Path                     | Access        | Description                          |
|--------|--------------------------|---------------|--------------------------------------|
| POST   | /api/auth/register       | Public        | Register (always as normal user)     |
| POST   | /api/auth/login          | Public        | Login, returns JWT + sets cookie     |
| POST   | /api/auth/logout         | Authenticated | Revokes the current token            |
| GET    | /api/auth/me             | Authenticated | Current user info                    |
| GET    | /api/categories/         | Authenticated | List categories                      |
| POST   | /api/categories/         | Admin only    | Create category                      |
| PUT    | /api/categories/{id}     | Admin only    | Update category                      |
| DELETE | /api/categories/{id}     | Admin only    | Delete category                      |
| GET    | /api/tasks/              | Authenticated | List my tasks                        |
| POST   | /api/tasks/              | Authenticated | Create a task                        |
| PUT    | /api/tasks/{id}          | Authenticated | Update a task (status locked post-due)|
| DELETE | /api/tasks/{id}          | Authenticated | Delete a task                        |
| GET    | /api/admin/tasks         | Admin only    | All users' tasks, filterable by `user_id`, `status`, `due_before`, `due_after` |

Full interactive docs (request/response schemas) are auto-generated at `/docs`.

## Notes
- All non-auth endpoints require a valid JWT, sent either as `Authorization: Bearer <token>`
  or via the `access_token` cookie set on login.
- Logout invalidates the specific token server-side (stored in a `revoked_tokens`
  table), not just a client-side cookie clear.
