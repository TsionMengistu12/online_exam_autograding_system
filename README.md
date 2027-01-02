# ExamFlow — Online Examination System

ExamFlow is a web-based examination platform for creating and managing exams, delivering timed assessments, grading submissions, and reviewing student performance. It is organized as a React frontend backed by Django REST services, with PostgreSQL databases and RabbitMQ events.

## What it includes

- **Administrator tools** for managing platform accounts, reviewing activity, and viewing system reports.
- **Instructor tools** for maintaining a question bank, creating examinations, and reviewing student results and question performance.
- **Student tools** for finding available and upcoming examinations, completing timed attempts, and reviewing results.
- **Authentication and account management** with role-based access and JWT tokens.
- **Automated grading and reporting** with events passed through RabbitMQ to notification and reporting workers.

## Technology

| Area | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite, Axios, React Router |
| Backend | Django, Django REST Framework, Gunicorn |
| Databases | PostgreSQL |
| Event broker | RabbitMQ |
| Local orchestration | Docker Compose |

## Repository layout

```text
.
├── api_gateway/                  # Optional public API gateway
├── frontend/                     # React and Vite application
├── infrastructure/
│   ├── docker-compose.yml        # Local application stack
│   └── postgres/                 # Database bootstrap scripts
├── services/
│   ├── auth_service/             # Authentication, users, and profiles
│   ├── question_service/         # Question bank
│   ├── exam_service/             # Examination management
│   ├── attempt_service/          # Student attempts and answers
│   ├── grading_service/          # Submission grading and events
│   ├── notification_service/     # Notifications and event consumer
│   └── reporting_service/        # Reporting and event consumer
├── .env.example                 # Local environment variable template
└── README.md
```

## Run locally

### Requirements

- Git
- Docker Desktop with Docker Compose
- Node.js and npm (for running the frontend outside Docker)

### Start the backend stack

From the repository root, create your local environment file from the template:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace every placeholder password and secret with your own values. Do not commit `.env` or share its contents.

Build and start PostgreSQL, RabbitMQ, all Django services, the API gateway, and the event workers:

```powershell
docker compose --env-file .env -f infrastructure/docker-compose.yml up --build
```

On first startup, Compose initializes the seven service databases and Django applies migrations as configured. Stop the stack with `Ctrl+C`. To stop and remove the containers while keeping database and RabbitMQ volumes:

```powershell
docker compose --env-file .env -f infrastructure/docker-compose.yml down
```

To delete the persisted local databases and RabbitMQ data as well, use `docker compose down -v`. This permanently removes local data.

### Start the frontend

In another terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Vite prints the local URL, usually `http://localhost:5173`. The frontend reads its API base URLs from `VITE_*_API_URL` variables. For local development, set them in `frontend/.env` to the local service origins:

```env
VITE_AUTH_API_URL=http://localhost:8001
VITE_QUESTION_API_URL=http://localhost:8002
VITE_EXAM_API_URL=http://localhost:8003
VITE_ATTEMPT_API_URL=http://localhost:8004
VITE_GRADING_API_URL=http://localhost:8005
VITE_NOTIFICATION_API_URL=http://localhost:8006
VITE_REPORTING_API_URL=http://localhost:8007
```

The frontend API clients append their service paths (`/api/auth`, `/api/questions`, `/api/exams`, `/api/attempts`, `/api/grading`, `/api/notifications`, and `/api/reports`). You can instead point the frontend at the API gateway if you update the frontend configuration and confirm the gateway routing and CORS settings match.

## Backend services

| Service | Local URL | Database |
| --- | --- | --- |
| Auth | `http://localhost:8001` | `auth_db` |
| Questions | `http://localhost:8002` | `question_db` |
| Exams | `http://localhost:8003` | `exam_db` |
| Attempts | `http://localhost:8004` | `attempt_db` |
| Grading | `http://localhost:8005` | `grading_db` |
| Notifications | `http://localhost:8006` | `notification_db` |
| Reporting | `http://localhost:8007` | `reporting_db` |
| API gateway | `http://localhost:8000` | — |

The API gateway provides interactive API documentation at `http://localhost:8000/api/docs/` and a schema at `http://localhost:8000/api/schema/`.

## Environment variables

The root `.env.example` documents local Docker Compose settings, including the database credentials, RabbitMQ credentials, Django signing secret, and internal service key. Copy it to `.env` and replace the placeholders before starting the stack.

For a hosted deployment, set environment variables in the hosting provider’s service settings. Do not put database passwords, Django secrets, internal service keys, or RabbitMQ credentials in frontend variables. `VITE_*` values are bundled into browser JavaScript and are public.

The frontend’s `frontend/.env.production` contains the public Render service URLs currently configured for production. It contains no credentials. Vite reads these values at build time, so rebuild and redeploy the static site after changing them.

## Deploying the frontend to Render

Create a Render **Static Site** connected to this repository and configure:

| Setting | Value |
| --- | --- |
| Root Directory | `frontend` |
| Build Command | `npm ci && npm run build` |
| Publish Directory | `dist` |

The production frontend currently targets these service origins:

| Service | Public URL |
| --- | --- |
| Auth | `https://online-exam-auth.onrender.com` |
| Questions | `https://online-exam-question.onrender.com` |
| Exams | `https://online-exam-exam.onrender.com` |
| Attempts | `https://online-exam-attempt.onrender.com` |
| Grading | `https://online-exam-grading.onrender.com` |
| Notifications | `https://online-exam-notification.onrender.com` |
| Reporting | `https://online-exam-reporting.onrender.com` |

Each backend service must allow the deployed frontend origin through CORS. Free Render web services can sleep while idle, and free Postgres databases are temporary. The notification and reporting consumers are separate worker processes in the local Compose setup; confirm where these workers and RabbitMQ run before relying on event-based features in production.

## Useful frontend commands

Run from `frontend/`:

```powershell
npm run dev       # Start the local Vite development server
npm run build     # Type-check and create the production bundle in dist/
npm run preview   # Preview the production bundle locally
npm run lint      # Run ESLint
```

## Security notes

- Keep `.env` files containing secrets out of Git.
- Use strong, unique passwords for PostgreSQL and RabbitMQ.
- Set a long, random Django secret key and internal service key in each hosted environment.
- Restrict CORS to the frontend origin you control.
- Treat all `VITE_*` values as public.

