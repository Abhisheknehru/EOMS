# Engineering Operations Management System (EOMS)

> Full-stack Engineering Operations Management System built with **Django REST Framework** + **Next.js 15**.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15, TypeScript, App Router, Tailwind CSS, shadcn/ui, Zustand, React Query |
| Backend | Django 5, Django REST Framework, SimpleJWT, Celery, drf-spectacular |
| Database | PostgreSQL 16 |
| Cache / Broker | Redis 7 |
| Reverse Proxy | Nginx |
| CI/CD | GitHub Actions |
| Containers | Docker Compose |

## Quick Start (Development)

```bash
# 1. Clone and enter the repo
git clone https://github.com/Client-Core-Tech/Jasper-ecoms.git
cd Jasper-ecoms

# 2. Set up environment
cp .env.example .env
# Edit .env with your values

# 3. Start core services
docker compose up -d

# 4. Start optional dev tools (Flower, pgAdmin, MailHog)
docker compose --profile tools up -d

# 5. Create superuser
make seed
```

## Service URLs (Development)

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/api/docs/ |
| ReDoc | http://localhost:8000/api/redoc/ |
| Django Admin | http://localhost:8000/admin/ |
| Flower (Celery) | http://localhost:5555 |
| pgAdmin | http://localhost:5050 |
| MailHog | http://localhost:8025 |

## Health Checks

```bash
curl http://localhost:8000/api/health/         # alive
curl http://localhost:8000/api/health/db/      # postgres
curl http://localhost:8000/api/health/redis/   # redis
curl http://localhost:8000/api/health/celery/  # celery workers
curl http://localhost:8000/api/health/storage/ # storage backend
curl http://localhost:8000/api/health/all/     # all checks combined
```

## Development Commands

```bash
make dev          # start all services
make down         # stop all services
make migrate      # run DB migrations
make seed         # create superuser
make test         # run backend tests
make lint         # lint backend
make format       # format backend code
make logs         # tail all logs
make shell        # open Django shell
make shell-db     # open PostgreSQL shell
```

## Project Structure

```
eoms/
├── eoms-backend/          # Django REST API
│   ├── config/            # Settings (base/dev/prod), Celery, URLs
│   ├── core/              # Shared base models, permissions, utilities
│   ├── users/             # Custom User model + JWT auth
│   ├── rbac/              # Role-Based Access Control
│   ├── health/            # Health check endpoints
│   └── api/v1/            # API v1 router
├── eoms-frontend/         # Next.js 15 application
│   └── src/
│       ├── app/           # App Router pages
│       ├── components/    # UI components
│       ├── lib/           # API client, auth context, query client
│       ├── store/         # Zustand state stores
│       └── types/         # TypeScript type definitions
├── nginx/                 # Reverse proxy configuration
└── .github/workflows/     # CI/CD pipelines
```

## Sprint Progress

- [x] **Sprint 0** — Project Foundation (current)
- [ ] **Sprint 1** — Employees & Departments module
- [ ] **Sprint 2** — Projects module
- [ ] **Sprint 3** — Attendance module
- [ ] **Sprint 4** — Production Entries module
- [ ] **Sprint 5** — Documents & Revisions module
- [ ] **Sprint 6** — Reporting & Analytics