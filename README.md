# Engineering Operations Management System (EOMS)

> Full-stack Engineering Operations Management System built with **Django REST Framework** + **Next.js 15**.  
> Backend: Django REST API. Frontend: Next.js 15 App Router with Tailwind CSS + shadcn/ui.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, TypeScript, App Router, Tailwind CSS, shadcn/ui, Zustand, TanStack React Query |
| Backend | Django 5, Django REST Framework, SimpleJWT, Celery, drf-spectacular |
| Database | PostgreSQL 16 |
| Cache / Broker | Redis 7 |
| Reverse Proxy | Nginx |
| CI/CD | GitHub Actions |
| Containers | Docker Compose |

---

## Quick Start (Development)

```bash
# 1. Clone and enter the repo
git clone https://github.com/Client-Core-Tech/Jasper-ecoms.git
cd Jasper-ecoms

# 2. Set up environment
cp .env.example .env
# Edit .env — set DJANGO_SECRET_KEY, DB credentials, CORS origins

# 3. Start all services (using for initial start up)
docker compose up -d
#just starting the docker compose 
docker compose ps

# 4. Run database migrations
docker compose exec backend python manage.py migrate

# 5. Create superuser
make seed

# 6. Optional dev tools (Flower, pgAdmin, MailHog)
docker compose --profile tools up -d
```

---

## Service URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/api/docs/ |
| ReDoc | http://localhost:8000/api/redoc/ |
| Django Admin | http://localhost:8000/admin/ |
| Flower (Celery) | http://localhost:5555 |
| pgAdmin | http://localhost:5050 |
| MailHog | http://localhost:8025 |

---

## Default Credentials & Demo Accounts

### System Admin
| Account | Email | Password |
|---|---|---|
| Superuser | `admin@eoms.local` | Set via `DJANGO_SUPERUSER_PASSWORD` in `.env` |
| New employees (auto-set) | their email | `EOMSUser@1234!` — must be reset via Django admin |

### Seeded Demo Accounts (for UAT & Security Testing)
Use these accounts to test the **data isolation layer** across roles:
| Role | Email | Password | Section / Team | Access Level |
|---|---|---|---|---|
| **Managing Director** | `md@jasper.com` | `EOMSUser@1234!` | Global Management | Global (View all projects/documents) |
| **Section Manager** | `secmgr@jasper.com` | `EOMSUser@1234!` | Steel Detailing Section | Section-wide (View section projects/production) |
| **Checker** | `checker.a@jasper.com` | `EOMSUser@1234!` | Alpha Team (Steel Detailing) | Team-wide (View team production/assigned projects) |
| **Draftsman** | `draftsman@jasper.com` | `EOMSUser@1234!` | Alpha Team (Steel Detailing) | Personal (View only assigned projects) |

---

## Database Seeding

We have introduced role seeding and demo dataset scripting to prepare the application for UAT or client demo.

```bash
# 1. Run migrations first
make migrate

# 2. Seed the 12 corporate roles (Managing Director, Checker, Draftsman, etc.)
make seed-roles

# 3. Seed demo accounts, department/section structures, and projects
make seed-demo
```

---

## Organizational Hierarchy & Data Isolation

The system models the client's corporate hierarchy structure:
`Department ➔ Section ➔ Team ➔ Employee`

### The 12 Corporate Roles
1. **System Admin** (Global)
2. **Managing Director** (Global)
3. **Operations Manager** (Global)
4. **Technical Manager** (Global)
5. **Project Manager** (Assigned Projects)
6. **Section Manager** (Section Scope)
7. **Assistant Section Manager** (Section Scope)
8. **Checker** (Team Scope)
9. **Draftsman** (Assigned Scope)
10. **Data Entry Operator** (Assigned Scope)
11. **Document Controller** (Configurable Scope)
12. **HR** (Staff Management Scope)

### Data Isolation Rules (Row-Level Security)
*   **Global Viewers** (MD, Ops Mgr, Tech Mgr, Doc Controller) can view all projects and documents across all departments.
*   **Section Managers** can only view projects/documents and employees belonging to their section/department.
*   **Checkers** can only view/verify production entries submitted by draftsmen within their specific Team.
*   **Draftsmen** can only view projects and documents to which they are explicitly assigned.

---

## Development Commands

```bash
make dev          # start all services
make down         # stop all services
make migrate      # run DB migrations
make seed         # create superuser
make seed-roles   # seed standard ALEF/Jasper roles
make seed-demo    # seed demo database (managers, employees, relationships)
make test         # run backend tests
make lint         # lint backend (flake8 + mypy)
make format       # format backend (black + isort)
make logs         # tail all container logs
make shell        # open Django shell
make shell-db     # open PostgreSQL shell
```

---

## Project Structure

```
Dashboard_2nd/
├── eoms-backend/               # Django REST API
│   ├── config/                 # Settings (base/dev/prod), Celery, root URLs
│   ├── core/                   # Abstract base models, permissions, pagination, utils
│   ├── users/                  # Custom User model (email-based) + JWT auth views
│   ├── rbac/                   # Role-Based Access Control models + auth backend
│   ├── health/                 # Liveness + dependency health check endpoints
│   ├── masters/                # Departments, Sections, Drawing Categories, Roles CRUD
│   ├── employees/              # Employee profile (extends User) CRUD
│   └── api/v1/                 # API v1 URL router
│
├── eoms-frontend/              # Next.js 15 App Router application
│   └── src/
│       ├── app/
│       │   ├── (auth)/         # Login page
│       │   └── (dashboard)/    # Protected pages: dashboard, masters, projects, etc.
│       ├── components/layout/  # Header, Sidebar, Dialog
│       ├── lib/
│       │   ├── api/            # Axios client + per-module API functions
│       │   └── auth/           # Auth context provider
│       ├── store/              # Zustand auth store
│       └── types/              # TypeScript interfaces for all entities
│
├── nginx/                      # Reverse proxy config
└── .github/workflows/          # CI/CD pipelines
```

---

## API Reference

### Authentication — `/api/v1/auth/`

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/v1/auth/login/` | Public | Email + password → JWT access + refresh tokens + user object |
| POST | `/api/v1/auth/refresh/` | Public | Refresh token → new access token |
| POST | `/api/v1/auth/logout/` | Required | Blacklist refresh token |
| GET | `/api/v1/auth/me/` | Required | Get current user profile (with roles) |
| PATCH | `/api/v1/auth/me/` | Required | Update first_name, last_name, phone_number, avatar |
| POST | `/api/v1/auth/change-password/` | Required | Change password (blacklists existing tokens) |

### Masters — `/api/v1/masters/`

All endpoints require authentication. Codes are auto-uppercased. System roles cannot be deleted.

| Method | Endpoint | Description |
|---|---|---|
| GET / POST | `/api/v1/masters/departments/` | List all / create department |
| GET / PATCH / DELETE | `/api/v1/masters/departments/{id}/` | Retrieve / update / delete |
| GET / POST | `/api/v1/masters/sections/` | List all / create section |
| GET / PATCH / DELETE | `/api/v1/masters/sections/{id}/` | Retrieve / update / delete |
| GET / POST | `/api/v1/masters/drawing-categories/` | List all / create drawing category |
| GET / PATCH / DELETE | `/api/v1/masters/drawing-categories/{id}/` | Retrieve / update / delete |
| GET / POST | `/api/v1/masters/roles/` | List all / create role |
| GET / PATCH / DELETE | `/api/v1/masters/roles/{id}/` | Retrieve / update / delete (system roles protected) |

### Employees — `/api/v1/employees/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/employees/` | Paginated list. Query params: `search`, `department`, `role`, `is_active` |
| POST | `/api/v1/employees/` | Create employee — creates User + Employee profile + assigns Role atomically |
| GET | `/api/v1/employees/{user_id}/` | Get single employee (flat response: user fields + employee_code + dept + section + roles) |
| PATCH | `/api/v1/employees/{user_id}/` | Update employee fields |
| POST | `/api/v1/employees/{user_id}/toggle-status/` | Flip `is_active` on the user account |

### Health — `/api/health/`

| Endpoint | Description |
|---|---|
| `/api/health/` | Liveness probe (no DB call) |
| `/api/health/db/` | PostgreSQL connectivity + latency |
| `/api/health/redis/` | Redis ping + latency |
| `/api/health/celery/` | Celery worker ping + latency |
| `/api/health/storage/` | Storage backend write/delete test |
| `/api/health/all/` | All checks combined |

---

## Sprint Progress

### ✅ Sprint 0 — Project Foundation
**Backend built:**
- Custom `User` model using email as the primary identifier (no username field)
- JWT authentication: login, token refresh, logout (with blacklist), `/me` profile endpoint, change-password
- `RBACBackend` — custom Django auth backend integrating roles and permissions with `user.has_perm()`
- RBAC models: `Permission`, `Role`, `RolePermission`, `UserRole` (time-bounded, audit-logged)
- Health check endpoints for all infrastructure dependencies (DB, Redis, Celery, Storage)
- Core shared utilities: `BaseModel` (UUID + timestamps + soft-delete), standard pagination envelope, consistent error response format, `IsAuthenticated` / `IsOwner` / `HasRBACPermission` permission classes
- Rate limiting: 10/min on auth endpoints, 200/min for authenticated users
- OpenAPI 3.0 schema via drf-spectacular (Swagger UI + ReDoc)

**Frontend built:**
- Login page wired to real backend — JWT stored in secure cookies, auto-refresh on 401
- Full dashboard layout with sidebar navigation
- All feature pages scaffolded (masters, projects, attendance, production, documents, reports, admin)
- Everything beyond login used `mockService` (localStorage) pending backend sprints

---

### ✅ Sprint 1 — Masters & Employees
**Backend built:**

`masters` Django app:
- `Department` model — UUID pk, `code` (unique, auto-uppercased), `name` (unique), timestamps
- `Section` model — same structure as Department
- `DrawingCategory` model — same structure, used to categorize production entries
- Full CRUD REST endpoints for all three models (`ListCreate` + `RetrieveUpdateDestroy`)
- `code` field added to existing RBAC `Role` model (nullable unique, migration `0003_role_code`)
- Roles exposed via the same masters CRUD pattern; system roles (`is_system_role=True`) are protected from deletion

`employees` Django app:
- `Employee` profile model — UUID pk, `OneToOneField` → `User`, `employee_code` (unique), `department` FK → `masters.Department` (SET_NULL), `section` FK → `masters.Section` (SET_NULL)
- `EmployeeSerializer` — flat read response combining User fields (id, email, first_name, last_name, full_name, phone_number, avatar, is_active, date_joined, last_login, roles) with Employee fields (employee_code, department name, section name)
- `POST /api/v1/employees/` — atomic transaction: creates `User` + `Employee` profile + `UserRole` in one request; default password set to `EOMSUser@1234!`
- `PATCH /api/v1/employees/{user_id}/` — updates User fields and Employee fields in one request; validates duplicate email/code
- `POST /api/v1/employees/{user_id}/toggle-status/` — flips `User.is_active`
- Server-side filtering: `?search=`, `?department=`, `?role=`, `?is_active=`

**Frontend wired:**
- `src/lib/api/masters.ts` — typed functions for all masters CRUD (departments, sections, drawing-categories, roles)
- `src/lib/api/employees.ts` — typed functions for employee list, create, update, toggleStatus
- `masters/departments/page.tsx` → real API (async, loading state, API error display)
- `masters/sections/page.tsx` → real API
- `masters/drawing-categories/page.tsx` → real API
- `masters/roles/page.tsx` → real API
- `masters/employees/page.tsx` → real API (loads departments, sections, roles as dropdowns from API; parallel fetch with `Promise.all`)
- `dashboard/page.tsx` → employee count from real API; projects/attendance/production still use mockService until those sprints ship

---

### 🔲 Sprint 2 — Projects & Attendance
- `projects` Django app: `Project`, `ProjectAssignment`
- `attendance` Django app: `AttendanceRecord`, `LeaveRequest` (Payroll-ready structure)
- Frontend: Projects and Attendance pages wired to real API

### 🔲 Sprint 3 — Production Management
- `production` Django app: Production Entry, Production Approval workflow, Production History, Productivity Tracking
- Frontend: Production entry and approval pages wired to real API

### 🔲 Sprint 4 — Document Control & Revisions
- `documents` Django app: Document Upload, Versioning, Approval, Revision Management, Revision Charges
- Frontend: Documents page wired to real API

### 🔲 Sprint 5 — Reports & Administration
- Aggregate endpoints for Dashboard, Reports & Exports
- Audit Logs, System Settings
- UAT and Production Deployment
