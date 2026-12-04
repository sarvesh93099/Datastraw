# DataStraw Roster Management

I built DataStraw to help a team plan work schedules for the month. It prepares a roster, checks whether client work has enough people, and shows any gaps for a manager to review.

**Live demo:** [datastraw-psi.vercel.app](https://datastraw-psi.vercel.app)

## What it does

- Builds a daily schedule for each active employee.
- Takes approved leave, weekly days off, and holidays into account.
- Checks that each client process has enough working people.
- Lets a manager change a person's daily status and export the roster as a CSV file.

The demo starts with fictional data: 30 employees, four teams, 25 clients, and four types of work.

## How I approached it

I kept employee details, team membership, client work, time off, and daily schedules as separate records. That makes the rules easier to follow and update.

When a manager prepares a month, the app creates a first draft from the saved availability and leave. It then checks coverage. If too few assigned people are working on a required day, the app flags the gap so the manager can decide what to do. The schedule is a starting point for review, not an automatic final decision.

## Technology

- React and Vite for the website
- FastAPI for the API
- SQLAlchemy and SQLite for data storage
- Vercel for the live demo

## Run it on your computer

Start the API in one terminal from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd backend
uvicorn app.main:app --reload
```

Start the website in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local address shown by Vite. The development server sends API requests to the local FastAPI service.

## What I would improve next

Before using this with real employee data, I would connect a persistent database and add sign-in. I would also add easier screens for editing work rules and time off, plus tests for leave, holidays, and coverage edge cases.

The live demo currently uses SQLite in Vercel's temporary storage. It is suitable for trying the demo, but saved changes are not guaranteed to remain there.
