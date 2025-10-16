# Spy Cat Agency — API Workflow

## Overview
REST API to manage Spy Cats, Missions, and Targets. Built with Django 4.2 and DRF. Schema docs available via Swagger UI.

## Tech
- Django, Django REST Framework
- drf-spectacular (OpenAPI/Swagger)
- requests (TheCatAPI integration)
- LocMem cache for breed list

## Setup
1) Create and activate venv
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Configure environment
- Copy `.env.sample` to `.env` and adjust if needed (most defaults work locally).

4) Apply migrations
```bash
python manage.py migrate
```

5) Run
```bash
python manage.py runserver 127.0.0.1:8001
```

6) Docs
- Swagger UI: http://127.0.0.1:8001/api/docs/
- OpenAPI JSON: http://127.0.0.1:8001/api/schema/

## API Workflow
### 1) Cats
- Create a cat (breed validated against TheCatAPI; result cached)
  - POST `/api/cats/`
  - Body: `{ "name": "Tom", "years_of_experience": 3, "breed": "Abyssinian", "salary": "1200.00" }`
- List cats
  - GET `/api/cats/`
- Get single cat
  - GET `/api/cats/{id}/`
- Update salary only
  - PATCH `/api/cats/{id}/`
  - Body: `{ "salary": "1500.00" }`
- Delete cat
  - DELETE `/api/cats/{id}/`

Notes:
- Breed list fetched from `https://api.thecatapi.com/v1/breeds` and cached (TTL). If API is down and cache empty, validation fails.

### 2) Missions (create + list + retrieve)
- Create a mission with targets (1–3 targets, names unique within mission)
  - POST `/api/missions/`
  - Body:
```json
{
  "targets": [
    { "name": "T1", "country": "FR", "notes": "n1" },
    { "name": "T2", "country": "DE", "notes": "n2" }
  ]
}
```
- List missions (includes targets)
  - GET `/api/missions/`
- Get single mission (includes targets)
  - GET `/api/missions/{id}/`

Rules:
- Targets are created with `is_complete=false` by default at creation time.

### 3) Assign a cat to a mission
- PATCH `/api/missions/{id}/assign`
- Body:
```json
{ "cat_id": 1 }
```
Validation:
- Cannot assign a completed mission.
- Cat cannot have another active (not completed) mission.

### 4) Update mission targets (notes / mark complete)
- PATCH `/api/missions/{id}/targets/{target_id}`
- Body (both fields optional):
```json
{ "notes": "updated text", "is_complete": true }
```
Rules:
- Notes cannot be updated if the target or the mission is completed.
- A target cannot be “un-completed” (no `false` after completion).
- When all targets in a mission become complete, the mission becomes complete.

### 5) Delete a mission
- DELETE `/api/missions/{id}`
- Rule: a mission cannot be deleted if it is assigned to a cat (409 Conflict).

## Error semantics
- 400: Validation errors (invalid payloads, invalid breed, duplicate target names, etc.)
- 404: Resource not found
- 409: Business rule conflicts (assign restrictions, target notes on completed, delete assigned mission)

## Data Model (brief)
- Cat: name, years_of_experience, breed, salary
- Mission: cat (nullable), is_complete
- Target: mission, name, country, notes, is_complete, completed_at

## Curl snippets
Create cat
```bash
curl -sS -H 'Content-Type: application/json' \
  -d '{"name":"Tom","years_of_experience":3,"breed":"Abyssinian","salary":"1200.00"}' \
  http://127.0.0.1:8001/api/cats/
```

Create mission
```bash
curl -sS -H 'Content-Type: application/json' \
  -d '{"targets":[{"name":"T1","country":"FR","notes":"n1"}]}' \
  http://127.0.0.1:8001/api/missions/
```

Assign cat
```bash
curl -sS -H 'Content-Type: application/json' \
  -d '{"cat_id":1}' \
  http://127.0.0.1:8001/api/missions/1/assign/
```

Update target
```bash
curl -sS -H 'Content-Type: application/json' \
  -d '{"notes":"new note","is_complete":true}' \
  http://127.0.0.1:8001/api/missions/1/targets/1/
```

Delete mission
```bash
curl -X DELETE -sS http://127.0.0.1:8001/api/missions/1/
```

## Env
- See `.env.sample`. Defaults suffice for local dev.

## Notes
- Swagger UI at `/api/docs/` reflects request/response bodies for custom actions.
- Basic N+1 mitigations added via `select_related("cat")` and `prefetch_related("targets")` on missions listing/retrieval.
