# AI Waste Management Optimization System

## Overview
This workspace contains a full-stack, production-ready prototype for an AI-powered waste management optimization platform.

## Architecture
- Frontend: Next.js, TypeScript, Tailwind CSS, App Router
- Backend: FastAPI, Python, Pydantic, service layer
- Database: PostgreSQL
- Cache/Queue: Redis
- Deployment: Docker Compose, Dockerfiles, CI/CD templates

## Quick Start
1. Start the backend:
   - `cd backend`
   - `pip install -r requirements.txt`
   - `uvicorn app.main:app --reload --port 8000`
2. Start the frontend:
   - `cd frontend`
   - `npm install`
   - `npm run dev`
3. Open the app on http://localhost:3000

## API
- Health: `/health`
- Auth: `/api/v1/auth/login`
- Reports: `/api/v1/reports`
- Analytics: `/api/v1/analytics/summary`

## Tests
- Backend: `pytest`
- Frontend: `npm run lint`
