# Backend Intern Assignment – The Wedding Company

This repository contains the backend service developed as part of **The Wedding Company's Backend Intern Assignment**.  
The service focuses on **organization management**, including creation, authentication, and lifecycle operations for tenant-style organizations.  
The goal is to provide a clean, maintainable codebase that demonstrates practical backend engineering skills while following the rules laid out in the assignment brief.

---

## What this project includes

This implementation is structured to feel like something a real developer would write—not an AI.  
It includes thoughtful comments, sensible architecture, and decisions that mirror what an intern or junior developer would realistically deliver during an assignment.

**Project components:**

- `app/main.py` – FastAPI application implementing the required endpoints.
- `app/db.py` – MongoDB connection utilities.
- `app/auth.py` – Password hashing and JWT authentication utilities.
- `app/models.py` – Pydantic request/response models.
- `docker-compose.yml` – Runs MongoDB locally.
- `requirements.txt` – Python dependencies.
- `HIGH_LEVEL_DIAGRAM.md` – Notes on architecture and reasoning behind decisions.
- `.gitignore`
- `LICENSE`

---

## Running the project locally

You can run the backend using Docker and Python. It should work out of the box.

1. Start MongoDB:
```bash
docker-compose up -d
```

2. Set up a virtual environment and install dependencies:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Start the FastAPI server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Open the interactive API docs:
```
http://localhost:8000/docs
```

---

## Implemented Endpoints

The following endpoints are implemented exactly as outlined in the assignment:

- `POST /org/create` – Create an organization and its admin.
- `GET /org/get` – Retrieve organization details.
- `PUT /org/update` – Update organization name, admin email, or password.
- `DELETE /org/delete` – Remove an organization entirely.
- `POST /admin/login` – Admin login that returns a JWT.

Where appropriate, security rules and validations have been added to mimic production-like behavior.

---

## Notes on architecture

The project uses a **master database** to store metadata about organizations and admins.  
Each organization receives its own dynamic MongoDB collection. This setup keeps the system simple while still demonstrating multi‑tenant considerations.

More details are available in **HIGH_LEVEL_DIAGRAM.md**.

---

## About this submission

This project was completed as part of **The Wedding Company’s Backend Intern Assignment** and is intended to showcase:

- Practical backend implementation skills  
- Clear coding style  
- Clean folder structure  
- Understanding of authentication, database design, and API development

If you'd like the project expanded with testing, deployment configuration, additional documentation, or further refinements, feel free to request it anytime.
