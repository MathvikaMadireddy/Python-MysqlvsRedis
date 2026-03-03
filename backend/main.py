# main.py
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import time
import json
from database import get_db           # Your MySQL connection
from redis_cache import redis_client  # Your Redis client

app = FastAPI(title="User Directory Management")

# Allow your frontend JS to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- Models -----------------
class User(BaseModel):
    id: int
    username: str
    email: str
    phone: str

class UserResponse(BaseModel):
    total_users: int
    fetch_time_ms: float
    source: str          # "cache" or "db"
    users: List[User]    # Python 3.8 compatible

# ----------------- Helper -----------------
def filter_users(users: List[dict], username: Optional[str], email: Optional[str], phone: Optional[str]):
    filtered = users
    if username:
        filtered = [u for u in filtered if username.lower() in u['username'].lower()]
    if email:
        filtered = [u for u in filtered if email.lower() in u['email'].lower()]
    if phone:
        filtered = [u for u in filtered if phone in u['phone']]
    return filtered

# ----------------- Root -----------------
@app.get("/")
def root():
    return {"message": "API is running! Visit /docs for Swagger UI"}

# ----------------- Fetch Users -----------------
@app.get("/users/mysql", response_model=UserResponse)
def fetch_mysql(
    username: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    phone: Optional[str] = Query(None)
):
    start = time.time()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    end = time.time()

    filtered_users = filter_users(users, username, email, phone)

    return UserResponse(
        total_users=len(filtered_users),
        fetch_time_ms=(end - start) * 1000,
        source="db",
        users=filtered_users
    )

@app.get("/users/redis", response_model=UserResponse)
def fetch_redis(
    username: Optional[str] = Query(None),
    email: Optional[str] = Query(None),
    phone: Optional[str] = Query(None)
):
    start = time.time()
    cached = redis_client.get("users")
    if cached:
        users = json.loads(cached)
        source = "cache"
    else:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        conn.close()
        redis_client.set("users", json.dumps(users))
        source = "db"
    end = time.time()

    filtered_users = filter_users(users, username, email, phone)

    return UserResponse(
        total_users=len(filtered_users),
        fetch_time_ms=(end - start) * 1000,
        source=source,
        users=filtered_users
    )

# ----------------- Add User -----------------
@app.post("/users")
def add_user(user: User):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE id=%s", (user.id,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="User ID already exists")

    cursor.execute(
        "INSERT INTO users (id, username, email, phone) VALUES (%s, %s, %s, %s)",
        (user.id, user.username, user.email, user.phone)
    )
    conn.commit()
    conn.close()
    redis_client.delete("users")  # Invalidate Redis cache
    return {"message": "User added successfully"}

# ----------------- Delete User -----------------
@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    redis_client.delete("users")  # Invalidate Redis cache

    if affected == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": f"User {user_id} deleted successfully"}

# ----------------- Clear Redis Cache -----------------
@app.post("/users/redis/clear")
def clear_cache():
    redis_client.delete("users")
    return {"message": "Redis cache cleared successfully"}