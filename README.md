# DataStraw roster management

A small operations workspace for planning monthly employee schedules and checking client process coverage. The frontend is a React and Vite app; the API is FastAPI with SQLAlchemy and SQLite.

## Run locally

### API

From the repository root, create and activate a virtual environment, then install the root requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd backend
uvicorn app.main:app --reload
```

The API starts at `http://localhost:8000`; interactive API documentation is at `/docs`. On first start, it creates the tables and fictional demo records if the employee table is empty. The local SQLite database is `backend/datastraw_roster.db`.

### Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local Vite URL shown in the terminal. The Vite development server proxies `/api` requests to `http://localhost:8000`, so the frontend works locally without a separate API URL setting. Set `VITE_API_URL` only if the API is hosted at a different address.

## Deploy to Vercel

The repository includes Vercel Services configuration for the Vite frontend and FastAPI backend. Push the repository to GitHub, import it into Vercel, and keep the project root set to the repository root. Vercel builds the frontend from `frontend/`, the API from `backend/`, and routes `/api/*` requests to FastAPI.

For a persistent live roster, add a managed PostgreSQL database and set the Vercel project environment variable `DATABASE_URL` to its connection URL for Production (and Preview if needed). The app uses SQLite locally; on Vercel without `DATABASE_URL` it falls back to temporary storage, which can be reset between function instances and is unsuitable for keeping roster edits. After setting the variable, redeploy so the function picks it up. The API seeds fictional demo records when the database is first initialized.

The public demo has no authentication, so anyone who can reach the deployment can use its roster endpoints. Add authentication before using it with real employee data.

## Planning workflow

1. Choose a month and prepare its roster.
2. Review the company, pod, or employee schedule. Each person has a daily status, and a day can be changed from the schedule.
3. Review coverage issues by client, process, and date. Make a schedule change and the app refreshes the issue list.
4. Export the prepared roster to CSV when it is ready to share.

The demo dataset has 30 employees, four pods, 25 fictional brands and four processes. Twenty brands (80%) have a dedicated employee covering their assigned processes. The other brands have small shared teams. Some employees have more than one brand responsibility.

## Scheduling assumptions

- `EmployeeAvailability` records marked unavailable on a weekday represent that employee's recurring weekly off. A weekday with no record is treated as available.
- Approved leave blocks a person for every date in its range. Pending leave does not block the schedule.
- The roster stores one daily status per employee. Assignments are continuing responsibilities; coverage validation counts every assigned employee with a working status against each applicable process.
- An operating rule controls Sunday and public-holiday operation and supplies a default minimum staffing level. A day-specific coverage requirement overrides that minimum for its weekday.
- When an active holiday is not covered by an operating rule, the process is considered closed for that holiday. On Sundays, processes are considered closed unless the rule enables Sunday operation.
- Generation is deterministic and prepares one schedule per person and date. Re-running it refreshes generated statuses after rule or leave changes while preserving statuses a manager manually changed. It does not optimize preferences or move people between teams. If the constraints cannot be satisfied, it lists the shortfall instead of hiding it.
- Manual schedule changes are saved immediately. The manager remains responsible for resolving flagged conflicts and deciding when to publish.

## Design notes

### 1. How are the core records and relationships modelled?

Employees belong to pods, pods identify a lead employee, brands describe client accounts, and processes describe operational work. Assignments link an employee to a brand and process, allowing people to support multiple responsibilities. Operating rules and coverage requirements attach to a brand/process pair. Availability, leave, holidays, and daily roster entries are separate records so recurring preferences and date-specific status do not have to be conflated.

### 2. How does roster generation validate constraints?

The generator walks every date in the selected month and every active employee. Approved leave, configured public holidays, and recurring unavailable weekdays determine each person's status. The validator then checks each assigned brand/process on days it is meant to operate, applying a weekday-specific coverage level when configured and otherwise using the process rule's minimum. It returns each shortfall with a date and the affected assignment IDs.

### 3. How are single-resource and multi-employee brands handled?

Both are ordinary assignment relationships. A single employee may carry several process assignments for one brand; a staffed brand may distribute processes across people or overlap an assignment. The same validation counts each assigned employee for the relevant process instead of assuming that every brand has the same team shape.

### 4. What if the only employee for a brand is unavailable?

The person's day is marked off or on leave, and validation reports that the brand's operating process has zero available assigned staff on the required day. The manager can change a status or update an assignment, then review the refreshed coverage result.

### 5. What happens when requirements cannot all be met?

The roster is still prepared so the team can review it, but every operating-day shortfall is shown as a coverage issue. The generator does not silently claim the plan is valid or automatically override a recurring off or approved leave.

### 6. What is automated and what remains under human control?

Daily statuses are prepared from the stored constraints and coverage is checked automatically. Managers decide how to resolve exceptions, approve leave through the leave endpoint, adjust the underlying rules and assignments, and choose when a plan is final. This keeps mandatory absences visible while leaving operational trade-offs with the person responsible for the client.

### 7. What would change if the company doubled in size?

I would move from local SQLite to a managed relational database, add migrations and database-level indexes for monthly queries, and separate roster generation into a versioned planning job. I would also add explicit roster versions and approval history so multiple managers can review changes safely.

### 8. What would be improved with another week?

I would add forms for editing individual operating rules, richer availability and holiday management, fairer weekly-off allocation, and a roster approval and publish flow. I would also add automated tests for holiday exceptions, overlapping assignments, leave changes, and coverage overrides.

## Submission checklist

The assessment also requests a publicly accessible deployment, repository URL, demo recording, approach note, and LinkedIn profile. These are release and submission steps that require the applicant's hosting account, personal links, and final review; they are not created by this local project setup.
