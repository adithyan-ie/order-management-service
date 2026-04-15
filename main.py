from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from database import get_connection, init_db
from models import RecipeCreate, RecipeUpdate, Recipe

app = FastAPI(
    title="Recipe Management API",
    description="REST API for managing recipes with PostgreSQL",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

# ─── Health Check ────────────────────────────────────────────────────────────

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Recipe Management API"}

# ─── GET all recipes ─────────────────────────────────────────────────────────

@app.get("/api/recipes", response_model=List[dict])
def get_recipes(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    conn = get_connection()
    cur = conn.cursor()

    conditions = []
    params = []

    if search:
        conditions.append("(title ILIKE %s OR description ILIKE %s OR ingredients ILIKE %s)")
        params += [f"%{search}%", f"%{search}%", f"%{search}%"]
    if category:
        conditions.append("category = %s")
        params.append(category)
    if difficulty:
        conditions.append("difficulty = %s")
        params.append(difficulty)

    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    params += [limit, offset]

    cur.execute(f"""
        SELECT * FROM recipes
        {where}
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
    """, params)

    recipes = cur.fetchall()
    cur.close()
    conn.close()

    return [dict(r) for r in recipes]

# ─── GET single recipe ────────────────────────────────────────────────────────

@app.get("/api/recipes/{recipe_id}")
def get_recipe(recipe_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM recipes WHERE id = %s", (recipe_id,))
    recipe = cur.fetchone()
    cur.close()
    conn.close()

    if not recipe:
        raise HTTPException(status_code=404, detail=f"Recipe {recipe_id} not found")
    return dict(recipe)

# ─── CREATE recipe ────────────────────────────────────────────────────────────

@app.post("/api/recipes", status_code=201)
def create_recipe(recipe: RecipeCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO recipes (title, description, ingredients, instructions,
                             prep_time, cook_time, servings, category, difficulty)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *
    """, (
        recipe.title, recipe.description, recipe.ingredients,
        recipe.instructions, recipe.prep_time, recipe.cook_time,
        recipe.servings, recipe.category, recipe.difficulty
    ))
    new_recipe = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return dict(new_recipe)

# ─── UPDATE recipe ────────────────────────────────────────────────────────────

@app.put("/api/recipes/{recipe_id}")
def update_recipe(recipe_id: int, recipe: RecipeUpdate):
    conn = get_connection()
    cur = conn.cursor()

    # Check exists
    cur.execute("SELECT id FROM recipes WHERE id = %s", (recipe_id,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail=f"Recipe {recipe_id} not found")

    updates = recipe.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")

    set_clause = ", ".join(f"{k} = %s" for k in updates)
    values = list(updates.values()) + [recipe_id]

    cur.execute(f"""
        UPDATE recipes SET {set_clause}
        WHERE id = %s RETURNING *
    """, values)

    updated = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return dict(updated)

# ─── DELETE recipe ────────────────────────────────────────────────────────────

@app.delete("/api/recipes/{recipe_id}")
def delete_recipe(recipe_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM recipes WHERE id = %s RETURNING id", (recipe_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if not deleted:
        raise HTTPException(status_code=404, detail=f"Recipe {recipe_id} not found")
    return {"message": f"Recipe {recipe_id} deleted successfully"}

# ─── GET categories ───────────────────────────────────────────────────────────

@app.get("/api/categories")
def get_categories():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT category FROM recipes WHERE category IS NOT NULL ORDER BY category")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [r["category"] for r in rows]

# ─── GET stats ────────────────────────────────────────────────────────────────

@app.get("/api/stats")
def get_stats():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            COUNT(*) as total,
            COUNT(DISTINCT category) as categories,
            ROUND(AVG(prep_time + cook_time)) as avg_total_time
        FROM recipes
    """)
    stats = dict(cur.fetchone())
    cur.close()
    conn.close()
    return stats
