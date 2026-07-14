# Implementation Plan: Production-Ready AI Waste Management System

This plan details the steps to turn the existing static hackathon prototype into a fully interactive, professional-grade, real-world application. It bridges the FastAPI backend and Next.js frontend with SQLite database persistence, user-role routing, active citizen reporting, live driver routing/completing, and admin dispatch control.

## User Review Required

> [!IMPORTANT]
> The database will be implemented using SQLite (`waste_management.db` in the backend root directory) to ensure it works out of the box without requiring manual setup of external services like PostgreSQL or Redis on the local machine. It will automatically check for PostgreSQL availability if run inside Docker.
> 
> A shared global navigation bar will be added to the Next.js frontend to allow seamless switching between portals (Citizen, Driver, Admin) during demonstrations.

## Open Questions
- None at this time. We will proceed with SQLite/PostgreSQL dual-mode compatibility.

## Proposed Changes

We will restructure both the backend and frontend components.

---

### Backend Components

#### [NEW] [database.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/database.py)
Create database schema models and session setup using SQLAlchemy.
- Define `User`, `Report`, and `SmartBin` tables.
- Add an initialization function `init_db()` that:
  - Creates the SQLite file database if it doesn't exist.
  - Has fallback support for PostgreSQL based on environment variables.
  - Seeds the database with default users (`john`/`citizen123`, `maria`/`driver123`, `admin`/`admin123`).
  - Seeds 6 initial smart bins across city zones.
  - Seeds 3 initial waste reports with varying status.

#### [MODIFY] [schemas.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/schemas.py)
Expand schema definitions for inputs and outputs:
- `UserCreate`, `UserResponse`
- `ReportCreate`, `ReportUpdateStatus`, `ReportAssignDriver`, `ReportResponse`
- `SmartBinResponse`, `SmartBinReport`
- `AnalyticsSummaryResponse`

#### [MODIFY] [auth.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/api/v1/endpoints/auth.py)
- Connect `/login` to the database with password verification.
- Add `/signup` endpoint to allow new citizens and drivers to register.
- Add `/drivers` endpoint to query and return list of all active drivers (for admin dispatch selection).

#### [MODIFY] [reports.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/api/v1/endpoints/reports.py)
- Modify `list_reports` and `create_report` to perform CRUD operations on the SQLite database.
- Auto-calculate priority using the `AIService` layer during creation.
- Add `POST /reports/{id}/assign` to assign a driver (admin operations).
- Add `PATCH /reports/{id}/status` to update report state, notes, and proof photo (driver operations). If set to "collected", increment user reward points.

#### [NEW] [smart_bins.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/api/v1/endpoints/smart_bins.py)
- Add endpoints to list smart bins `GET /api/v1/smart-bins` and report a full bin `POST /api/v1/smart-bins/{id}/report` which auto-generates a high-priority report.

#### [MODIFY] [analytics.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/api/v1/endpoints/analytics.py)
- Calculate real aggregate metrics from the database (total reports, carbon saved based on recycling categories, active collections).

#### [MODIFY] [api.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/api/v1/api.py)
- Include the new `/smart-bins` router.

#### [MODIFY] [main.py](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/backend/app/main.py)
- Trigger `init_db()` on application startup.

---

### Frontend Components

#### [MODIFY] [api.ts](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/lib/api.ts)
- Implement API wrapper requests for all new backend routes:
  - `registerUser(profile)`
  - `fetchReports(role, username)`
  - `createReport(reportData)`
  - `assignReportDriver(reportId, driverId)`
  - `updateReportStatus(reportId, status, notes, proofPhoto)`
  - `fetchSmartBins()`
  - `reportSmartBin(binId, citizenName)`
  - `fetchDrivers()`
  - `fetchAnalytics()`

#### [MODIFY] [layout.tsx](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/app/layout.tsx)
- Add a beautiful top Navbar component containing:
  - Portal links: Home, Citizen, Driver, Admin, About, Garbage Guide.
  - Active profile display showing role, name, region/zone, and a "Sign Out" button.
  - Micro-animations and active link highlighting.

#### [MODIFY] [page.tsx](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/app/page.tsx)
- Polish the Landing Page with stunning visual styling, quick links to signup/signin, and real metrics fetched from the backend analytics endpoint.

#### [MODIFY] [signup/page.tsx](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/app/signup/page.tsx)
- Integrate with `POST /api/v1/auth/signup`.
- Add dropdown for Role (Citizen, Driver), Name, Region/District selection.

#### [MODIFY] [citizen/page.tsx](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/app/citizen/page.tsx)
- Replace static cards with a fully interactive form to "Report Waste Overflow".
- Add an interactive Mock Map of local smart bins where citizens can view location markers and click "Report Full" to trigger a collection automatically.
- Display a real list of the citizen's reports showing status ("submitted", "assigned", "in-transit", "collected"), assigned driver name, and AI-predicted collection window.
- Display citizen's live Reward Points.

#### [MODIFY] [driver/page.tsx](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/app/driver/page.tsx)
- Build a task workspace showing Maria Lopez's (or logged in driver's) current routes.
- Implement step-by-step actions:
  - "Start Collection" -> changes report status to `in-transit`.
  - "Complete Collection" -> modal with notes field and mock photo selector. Submits to API to change status to `collected` and reward the citizen.
- Display real driver analytics (total tons collected, fuel efficiency rating, routes completed).

#### [MODIFY] [admin/page.tsx](file:///c:/Users/vidya/OneDrive/Desktop/hackathon/frontend/src/app/admin/page.tsx)
- Build a live operator console:
  - List all active reports with filters for status and category.
  - Display "Assign Driver" button for any `submitted` report. Clicking it reveals a dropdown of all drivers, assigning them instantly.
  - Display citywide smart bin monitoring table (location, category, fill level, battery).
  - Display real aggregate metrics from the backend analytics.

---

## Verification Plan

### Automated Tests
- Run `pytest` inside the `backend` folder to ensure core endpoints function correctly.
- Add database tests in `backend/tests/test_database.py` to assert correct SQLite setup.

### Manual Verification
- Ask the user to deploy to staging and test, verify UI changes on the browser, etc.
