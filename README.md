# DataStraw Roster Management

I built DataStraw to help a team plan work schedules for the month. It prepares a roster, checks whether client work has enough people, and shows any gaps for a manager to review.

**Live demo:** [datastraw-psi.vercel.app](https://datastraw-psi.vercel.app)

## What it does

- Builds a daily schedule for each active employee.
- Takes approved leave, weekly days off, and holidays into account.
- Checks that each client process has enough working people.
- Lets a manager change a person's daily status and export the roster as a CSV file.

The demo starts with fictional data: 30 employees, four teams, 25 clients, and four types of work.

## Design questions

### 1. How are employees, brands, processes, and pods connected?

Employees belong to pods, and each pod can have a lead. An assignment connects an employee to a brand and a process. Availability, leave, holidays, and coverage rules are kept as separate records so each can be changed without rewriting the others.

### 2. How is a roster created and checked?

The app makes one entry for each active employee on each day of the month. Approved leave, holidays, and weekly days off decide the person's status. It then checks whether enough assigned people are working for each client process and flags any shortfall.

### 3. How are one-person and shared brands handled?

They use the same assignment structure. For a one-person brand, one employee can be assigned to several processes; for a shared brand, multiple employees can cover the work together.

### 4. What if the person responsible for a brand is unavailable?

The person is marked on leave, off, or on holiday as appropriate. If that leaves a required process without enough people, the app reports a coverage gap for the manager to resolve.

### 5. What if the rules cannot all be met?

The app still prepares a roster and shows where staffing falls short. It does not hide the problem by changing the rules or assigning someone automatically.

### 6. What is automatic, and what stays with the manager?

The app prepares daily statuses and checks coverage. The manager decides how to handle gaps and can make schedule changes; those decisions need to reflect the team's real work.

### 7. What would change if the team and client list doubled?

I would move from SQLite to a managed database, add migrations and indexes, and make roster generation run as a background job. I would also add change history so managers can see what was edited and when.

### 8. What would I improve with one more week?

I would first add screens for editing availability and work rules, then add tests for leave, holidays, and low coverage. That would make the app easier to maintain and help catch scheduling problems earlier.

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

The live demo currently uses SQLite in Vercel's temporary storage. It is suitable for trying the demo, but saved changes are not guaranteed to remain there.
