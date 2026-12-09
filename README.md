# Generative Courses

Describe what you want to learn, get a full curriculum back — structured weeks, lessons, and quizzes, generated live and streamed to the browser as it's built.

**Live demo:** https://generative-courses.vercel.app/ — *sign-in is currently offline: the original Supabase project was shut down. Run your own copy with the steps below (about 5 minutes).*
**Backend API:** https://generative-courses-api.onrender.com

![Generative Courses screenshot](docs/screenshot.png)


## What it does

Type a topic and a duration (e.g. "Rust programming", 2 weeks) and the app:

1. Streams live progress while an LLM designs the curriculum
2. Validates the output against a strict schema, auto-retrying with the model's own error fed back in if it doesn't match
3. Saves the finished course to your account
4. Lets you take a quiz per lesson, scored server-side

Everything is authenticated per-user — your courses are private to your account, enforced at the database level, not just in application code.

## Why it's built this way

**Structured output, not just prompting.** The hardest part of this project isn't calling an LLM — it's getting it to reliably return data matching an exact schema every time. `Course`/`Week`/`Lesson`/`QuizQuestion` are defined once as Pydantic models; that same schema is dumped into the LLM's prompt via `model_json_schema()`, and every response is validated against it. On a mismatch, the system retries with the actual validation error fed back to the model — up to 3 attempts — rather than blindly re-asking.

**Streaming via Server-Sent Events.** Course generation takes 15–30 seconds. Rather than a blank spinner, the backend streams named status events (`status`, `complete`, `error`) over SSE, and the frontend's `EventSource` listens for each. This is also why saving a course is a *separate* authenticated request after generation completes: `EventSource` can't send custom headers, so it can't carry an auth token — a real constraint, not a design preference.

**One JSONB column, not normalized tables.** A course is always read and written as a whole — there's no use case for querying "all lessons about recursion across every course." Given that access pattern, one `data JSONB` column holding the entire nested `Course` object is the correct choice over four join-heavy tables, not a shortcut. `topic` is kept as its own indexed column alongside it specifically so the course list view doesn't have to unpack JSON just to show a title.

**Row Level Security, not application-level checks.** Every `courses` row is gated by a Postgres RLS policy (`auth.uid() = user_id`), enforced at the database layer regardless of what the API code does. Even a bug in a route handler that forgot to filter by user couldn't leak another user's data — the database itself refuses.

**Server-side quiz scoring.** The quiz-check endpoint re-fetches the course from the database rather than trusting client-submitted "correct" answers. Worth being honest about a real limitation: because the full course (including answer keys) is already sent to the browser when a course loads, this doesn't hide the answers from a curious user checking devtools — but it's the correct architectural pattern for the common case where quiz content and answers are fetched separately, and it's the right foundation if this were extended to track scores/attempts server-side later.

## Tech stack

| Layer | Choice |
|---|---|
| LLM | Groq (`llama-3.3-70b-versatile`), JSON mode |
| Backend | FastAPI, Pydantic, `sse-starlette` |
| Auth + DB | Supabase (Postgres + Auth + Row Level Security) |
| Frontend | React (Vite), plain CSS (no framework) |
| Deploy | Render (backend), Vercel (frontend) |

## Running locally

**Database (once):** create a free project at [supabase.com](https://supabase.com), then paste `supabase/schema.sql` into *SQL editor → Run*. Copy the project URL and anon key from *Project settings → API* into the backend and frontend `.env` files below.

**Backend:**
```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# create .env with GROQ_API_KEY, SUPABASE_URL, SUPABASE_ANON_KEY, DATABASE_URL (see backend/.env.example)
uvicorn app.main:app --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
# create .env with VITE_SUPABASE_URL, VITE_SUPABASE_ANON_KEY
npm run dev
```

## Known limitations

- Free-tier backend hosting spins down after inactivity — first request after idle time can take ~30–50s to wake up.
- Lesson count per week isn't tightly bounded (the model generates 5–7 lessons somewhat independent of requested duration); left loose intentionally, worth tightening with a stricter prompt or schema constraint.
- Quiz answer keys are visible in the browser's network response once a course loads, so server-side scoring is a correctness/architecture pattern here rather than a real secrecy boundary — see the note above.

## Part of a larger portfolio

This is project 3 of a 7-project AI engineering portfolio sprint. Other projects: a model router, a terminal coding agent, and more in progress.
