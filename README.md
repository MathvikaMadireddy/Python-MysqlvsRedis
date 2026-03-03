# User Directory Management System

A **User Directory Management** web application with **MySQL**, **Redis cache**, and a **colorful frontend dashboard**.  
Allows you to **add, fetch, search, and delete users**, with cache status and fetch time display.

---

## Features

- Add a new user (ID, username, email, phone)
- Delete a user by ID
- Fetch users from **MySQL** or **Redis cache**
- Cache hit/miss indication
- Fetch time display
- Search users by name, email, or phone
- Clear Redis cache
- Colorful dashboard with left User Form and right Data Panel
- Responsive table with alternating row colors

---

## Tech Stack

- **Backend:** FastAPI, Python 3.8+
- **Database:** MySQL
- **Cache:** Redis
- **Frontend:** HTML, CSS, JavaScript
- **Server:** Uvicorn
- **Browser:** Any modern browser

---

## Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd Python-MysqlvsRedis