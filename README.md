# Job-application-tracker
# Job Application Tracker API

A RESTful backend built with **FastAPI**, **SQLAlchemy**, and **JWT authentication** to help job seekers track applications, manage status pipelines (`Applied` → `Interview` → `Offer` / `Rejected`), and filter upcoming follow-up dates.

## Features
- **JWT Authentication:** Secure user registration, bcrypt password hashing, and bearer-token protected routes.
- **Full CRUD:** Create, read, update, and delete job applications scoped per user.
- **Status Pipeline & Validation:** Strict Pydantic enum validation (`Applied`, `Interview`, `Offer`, `Rejected`).
- **Smart Filtering:** Query applications by status and follow-up date range (`follow_up_before`, `follow_up_after`).
- **Interactive Docs:** Auto-generated Swagger UI (`/docs`) and ReDoc (`/redoc`).
- **Database Ready:** Uses SQLite out of the box and supports PostgreSQL via the `DATABASE_URL` environment variable.

## Quickstart

### 1. Clone and install dependencies
```bash
git clone [https://github.com/](https://github.com/)<your-username>/job-tracker-api.git
cd job-tracker-api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
