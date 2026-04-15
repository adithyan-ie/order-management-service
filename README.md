# 🍳 RecipeVault — Recipe Management App

A full-stack recipe management application with:
- **Frontend**: Vanilla HTML/CSS/JS served by Node.js
- **Backend**: Python FastAPI REST API
- **Database**: PostgreSQL

---

## Architecture

```
Browser (port 3000)
    ↓ HTTP
Node.js server (port 3000) — static files + API proxy
    ↓ HTTP proxy
Python FastAPI (port 8000) — REST endpoints
    ↓ SQL
PostgreSQL (port 5432)
```

---

## 🐳 Option A: Docker Compose (Easiest)

```bash
docker-compose up --build
```

Then open http://localhost:3000

---

## 🛠 Option B: Manual Setup

### 1. Start PostgreSQL

```bash
# Using Docker just for the DB:
docker run -d \
  --name recipe-db \
  -e POSTGRES_USER=recipeuser \
  -e POSTGRES_PASSWORD=recipepass \
  -e POSTGRES_DB=recipedb \
  -p 5432:5432 \
  postgres:16-alpine

# Or use a local Postgres installation and create:
# CREATE USER recipeuser WITH PASSWORD 'recipepass';
# CREATE DATABASE recipedb OWNER recipeuser;
```

### 2. Start Python Backend

```bash
cd backend
pip install -r requirements.txt

# Default connects to localhost:5432
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Custom DB URL:
export DATABASE_URL="postgresql://recipeuser:recipepass@localhost:5432/recipedb"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

API docs available at: http://localhost:8000/docs

### 3. Start Node.js Frontend

```bash
cd frontend
node server.js

# Custom backend URL:
export PYTHON_API="http://localhost:8000"
node server.js
```

Open: http://localhost:3000

---

## REST API Reference

| Method | Endpoint                  | Description            |
|--------|---------------------------|------------------------|
| GET    | /api/recipes              | List all recipes       |
| GET    | /api/recipes?search=X     | Search recipes         |
| GET    | /api/recipes?category=X   | Filter by category     |
| GET    | /api/recipes?difficulty=X | Filter by difficulty   |
| GET    | /api/recipes/:id          | Get single recipe      |
| POST   | /api/recipes              | Create recipe          |
| PUT    | /api/recipes/:id          | Update recipe          |
| DELETE | /api/recipes/:id          | Delete recipe          |
| GET    | /api/categories           | List unique categories |
| GET    | /api/stats                | App statistics         |
| GET    | /health                   | Health check           |

---

## Example POST /api/recipes

```json
{
  "title": "Spaghetti Carbonara",
  "description": "Classic Roman pasta dish",
  "ingredients": "200g spaghetti\n100g pancetta\n2 eggs\n50g Pecorino Romano\nBlack pepper",
  "instructions": "1. Cook pasta al dente\n2. Fry pancetta until crispy\n3. Mix eggs and cheese\n4. Combine off heat",
  "prep_time": 10,
  "cook_time": 20,
  "servings": 2,
  "category": "Dinner",
  "difficulty": "Medium"
}
```
