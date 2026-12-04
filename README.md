# DataStraw Roster Management

DataStraw helps managers plan monthly staff schedules and check that client work has enough coverage.

**Live demo:** [datastraw-psi.vercel.app](https://datastraw-psi.vercel.app)

The demo uses fictional data: 30 employees, four teams, 25 clients, and four work processes.

## What it does

- Creates a daily schedule for each active employee.
- Accounts for approved leave, weekly days off, and holidays.
- Flags client processes that do not have enough staff.
- Lets managers change a daily status and export the roster to CSV.

## Design decisions

### 1. How are employees, brands, processes, and pods connected?

Employees belong to pods, and each pod can have a lead. An assignment links an employee to a brand and process. Leave, availability, holidays, and coverage rules are stored separately.

### 2. How does the app create and check a roster?

It creates one entry per active employee for each day of the month. Leave, holidays, and weekly days off determine each status. The app then checks whether each client process has enough assigned people working.

### 3. How are one-person and shared brands handled?

Both use assignments. One employee can cover several processes for a brand, or multiple employees can share the work.

### 4. What if the person responsible for a brand is unavailable?

The app marks the person as off, on leave, or on holiday. If coverage falls below the required level, it flags the gap for a manager to resolve.

### 5. What if there are conflicting rules or too few people?

The app still prepares the roster and shows the staffing shortfall. It does not silently change the rules or assign a replacement.

### 6. What is automatic, and what stays with the manager?

The app prepares daily statuses and checks coverage. The manager reviews gaps and decides how to resolve them, since those choices depend on the team's real work.

### 7. What would change if the team and client list doubled?

I would move to a managed database, add migrations and indexes, and run roster generation as a background job. I would also add change history so managers can see what changed and when.

### 8. What would I improve with one more week?

I would add screens for editing availability and work rules, then add tests for leave, holidays, and low coverage. That would make the app easier to maintain and catch problems earlier.

## Technology

React, Vite, FastAPI, SQLAlchemy, and SQLite. The website and API are deployed on Vercel.

## Run locally

Start the API from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd backend
uvicorn app.main:app --reload
```

In a second terminal, start the website:

```powershell
cd frontend
npm install
npm run dev
```

Open the local address shown by Vite. It sends API requests to the local FastAPI server.

## Demo data note

The live demo uses SQLite in Vercel's temporary storage. It is fine for trying the app, but saved changes may not persist.
