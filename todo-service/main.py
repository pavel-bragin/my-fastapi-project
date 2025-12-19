from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os
from contextlib import contextmanager

app = FastAPI(title="TODO Service", version="1.0.0")

# Ensure data directory exists
DATA_DIR = "/app/data"
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "todo.db")


@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Initialize database and create table if not exists"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN NOT NULL DEFAULT 0
            )
        """)
        conn.commit()


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()


# Pydantic models
class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class Item(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "TODO Service",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.post("/items", response_model=Item, status_code=201)
async def create_item(item: ItemCreate):
    """Create a new TODO item"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, item.completed)
        )
        conn.commit()
        item_id = cursor.lastrowid
        
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        
        return Item(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"])
        )


@app.get("/items", response_model=list[Item])
async def get_all_items():
    """Get all TODO items"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items")
        rows = cursor.fetchall()
        
        return [
            Item(
                id=row["id"],
                title=row["title"],
                description=row["description"],
                completed=bool(row["completed"])
            )
            for row in rows
        ]


@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    """Get a specific TODO item by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        
        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")
        
        return Item(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"])
        )


@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item: ItemUpdate):
    """Update a TODO item by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if item exists
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Item not found")
        
        # Build update query dynamically based on provided fields
        updates = []
        params = []
        
        if item.title is not None:
            updates.append("title = ?")
            params.append(item.title)
        if item.description is not None:
            updates.append("description = ?")
            params.append(item.description)
        if item.completed is not None:
            updates.append("completed = ?")
            params.append(item.completed)
        
        if not updates:
            raise HTTPException(status_code=400, detail="No fields to update")
        
        params.append(item_id)
        query = f"UPDATE items SET {', '.join(updates)} WHERE id = ?"
        
        cursor.execute(query, params)
        conn.commit()
        
        # Fetch and return updated item
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        
        return Item(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"])
        )


@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int):
    """Delete a TODO item by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if item exists
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Item not found")
        
        cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        
        return None


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "database": "connected"}

