# Django Job Portal API Test

## Tasks

- Create job post (`POST /api/jobs/`)
- List all jobs (`GET /api/jobs/`)
- Apply to a job (`POST /api/apply/`)
- Get job summary with applicant count, sorted by most applied (`GET /api/jobs/summary/`)
- Apply limit: max 3/day per email

## Setup

```bash
git clone https://github.com/SanjithSK/job_portal.git
cd job_portal
python -m venv env
source env/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## API Endpoints

- `POST /api/jobs/` — Create a job post (`title`, `description`, `location`, `posted_by`)
- `GET /api/jobs/` — List all job posts
- `POST /api/apply/` — Apply for a job (`name`, `email`, `resume_link`, `applied_job`)
- `GET /api/jobs/summary/` — List all jobs with `applicant_count`, sorted by most applied

## Postman Collection

Import `postman_collection.json` into Postman (`Import` → select `postman_collection.json`). It includes all 4 endpoints with sample JSON payloads and a `base_url` variable defaulted to `http://127.0.0.1:8000`.
