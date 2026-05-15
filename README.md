# Travel Planner API

REST API for managing travel projects and places.

Built with:
- FastAPI
- SQLAlchemy
- SQLite
- Docker

---

# Setup

## Local Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

# Docker

## Build image

```bash
docker build -t travel-planner .
```

## Run container

```bash
docker run -p 8000:8000 travel-planner
```

---

# Swagger Documentation

http://127.0.0.1:8000/docs

---

# Endpoints

## Projects

| Method | Endpoint | Description |
|---|---|---|
| POST | `/projects` | Create project |
| GET | `/projects` | List all projects |
| GET | `/projects/{id}` | Get single project |
| PATCH | `/projects/{id}` | Update project |
| DELETE | `/projects/{id}` | Delete project |

---

## Places

| Method | Endpoint | Description |
|---|---|---|
| POST | `/projects/{id}/places` | Add place |
| GET | `/projects/{id}/places` | List project places |
| GET | `/projects/{id}/places/{place_id}` | Get single place |
| PATCH | `/projects/{id}/places/{place_id}` | Update place |

---

# Business Rules

- Maximum 10 places per project
- Duplicate places are not allowed
- Place must exist in Art Institute API
- Project cannot be deleted if any place is visited
- Project becomes completed when all places are visited

---

# Third Party API

Art Institute of Chicago API:

https://api.artic.edu/docs/#collections