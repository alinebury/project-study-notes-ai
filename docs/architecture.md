# Study Notes AI Architecture

## Frontend

- Next.js App Router
- TypeScript
- TailwindCSS v4
- Zustand for auth session
- TanStack Query for server state
- React Hook Form + Zod for form validation
- shadcn/ui-inspired component primitives

## Backend

- FastAPI with `/api/v1` versioned routes
- SQLAlchemy ORM
- Alembic migrations
- JWT authentication
- Pytest integration tests
- Seed service for local and Supabase bootstrap

## Domain Flow

1. User authenticates with email and password.
2. Dashboard submits a YouTube URL to the backend.
3. Backend validates the URL and generates a mocked Cornell summary pipeline.
4. Video and summary are stored in PostgreSQL on Supabase.
5. Frontend reads the library and summary details through authenticated requests.

## Notes

- The current MVP keeps the AI pipeline mocked for local stability, but the architecture already isolates that logic in the service layer for future OpenRouter and transcription integration.
- The backend tests use SQLite for speed and isolation, while runtime uses PostgreSQL via Supabase.
