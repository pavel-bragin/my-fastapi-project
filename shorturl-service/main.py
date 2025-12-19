from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from typing import Optional
import sqlite3
import os
import string
import random
from contextlib import contextmanager
from datetime import datetime

app = FastAPI(title="URL Shortener Service", version="1.0.0")

# Ensure data directory exists
DATA_DIR = "/app/data"
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")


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
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_id TEXT UNIQUE NOT NULL,
                full_url TEXT NOT NULL,
                created_at TEXT NOT NULL,
                access_count INTEGER DEFAULT 0
            )
        """)
        conn.commit()


def generate_short_id(length: int = 6) -> str:
    """Generate a random short ID"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()


# Pydantic models
class URLCreate(BaseModel):
    url: str


class URLResponse(BaseModel):
    short_id: str
    full_url: str
    short_url: str


class URLStats(BaseModel):
    short_id: str
    full_url: str
    created_at: str
    access_count: int


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "URL Shortener Service",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.post("/shorten", response_model=URLResponse, status_code=201)
async def shorten_url(url_data: URLCreate):
    """Create a shortened URL"""
    full_url = url_data.url
    
    # Validate URL format (basic check)
    if not full_url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=400,
            detail="URL must start with http:// or https://"
        )
    
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if URL already exists
        cursor.execute("SELECT short_id FROM urls WHERE full_url = ?", (full_url,))
        existing = cursor.fetchone()
        
        if existing:
            short_id = existing["short_id"]
        else:
            # Generate unique short_id
            while True:
                short_id = generate_short_id()
                cursor.execute("SELECT id FROM urls WHERE short_id = ?", (short_id,))
                if cursor.fetchone() is None:
                    break
            
            # Insert new URL
            created_at = datetime.utcnow().isoformat()
            cursor.execute(
                "INSERT INTO urls (short_id, full_url, created_at) VALUES (?, ?, ?)",
                (short_id, full_url, created_at)
            )
            conn.commit()
        
        return URLResponse(
            short_id=short_id,
            full_url=full_url,
            short_url=f"/{short_id}"
        )


@app.get("/stats/{short_id}", response_model=URLStats)
async def get_url_stats(short_id: str):
    """Get statistics and information about a shortened URL"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT short_id, full_url, created_at, access_count FROM urls WHERE short_id = ?",
            (short_id,)
        )
        row = cursor.fetchone()
        
        if row is None:
            raise HTTPException(status_code=404, detail="Short URL not found")
        
        return URLStats(
            short_id=row["short_id"],
            full_url=row["full_url"],
            created_at=row["created_at"],
            access_count=row["access_count"]
        )


@app.get("/{short_id}")
async def redirect_to_url(short_id: str):
    """Redirect to the original URL using short ID"""
    # Skip special paths
    if short_id in ["docs", "openapi.json", "health", "stats", "shorten"]:
        raise HTTPException(status_code=404, detail="Not found")
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT full_url FROM urls WHERE short_id = ?", (short_id,))
        row = cursor.fetchone()
        
        if row is None:
            raise HTTPException(status_code=404, detail="Short URL not found")
        
        # Increment access count
        cursor.execute(
            "UPDATE urls SET access_count = access_count + 1 WHERE short_id = ?",
            (short_id,)
        )
        conn.commit()
        
        return RedirectResponse(url=row["full_url"], status_code=307)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "database": "connected"}

