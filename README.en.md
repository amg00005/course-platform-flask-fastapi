**English** · [Español](README.md)

<p align="center"><img src="assets/header.svg" alt="Course cards" width="100%"></p>

# EFIWII: a course platform

A website for enrolling in courses, with students, teachers and administrators. Web Engineering II project (UAX).

**Author:** Amaia Martín Grande

**[Open the live demo](https://amg00005.github.io/course-platform-flask-fastapi/)**

[![Demo preview](assets/demo.png)](https://amg00005.github.io/course-platform-flask-fastapi/)

The demo is a static copy in Spanish. You can browse every screen and search courses, but nothing is saved.

## How it is built

- **Website (`frontend_app/`):** Flask. Sign-up, login, enrolment, profile and admin panel.
- **API (`backend_api/`):** FastAPI. Reads and edits courses and users in JSON, with automatic documentation at `/docs`.
- **Data (`database/`):** MySQL, with the schema and sample data.

## How to run it

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in user, password and SECRET_KEY
mysql -e "CREATE DATABASE efiwii CHARACTER SET utf8mb4"
mysql --default-character-set=utf8mb4 efiwii < database/schema.sql
mysql --default-character-set=utf8mb4 efiwii < database/seed_data.sql
uvicorn backend_api.main:app --port 8000
python frontend_app/app.py   # in another terminal
```

Open `http://localhost:5000`. Sample users, all with the password `1234`: `super@admin.com`, `admin@admin.com` and `pepe@correo.com`.

## Limitations

This is a learning project, not one to use with real data. The API has no authentication, and passwords are stored as unsalted SHA-256.
