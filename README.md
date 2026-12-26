[English](README.en.md) · **Español**

<p align="center"><img src="assets/cabecera.svg" alt="Tarjetas de cursos" width="100%"></p>

# EFIWII: plataforma de cursos

Web para apuntarse a cursos, con alumnos, profesores y administradores. Proyecto de Ingeniería Web II (UAX).

**Autora:** Amaia Martín Grande

**[Abrir la demo en el navegador](https://amg00005.github.io/course-platform-flask-fastapi/)**

[![Vista previa de la demo](assets/demo.png)](https://amg00005.github.io/course-platform-flask-fastapi/)

La demo es una copia estática. Puedes ver todas las pantallas y buscar cursos, pero no guarda nada.

## Cómo está hecha

- **Web (`frontend_app/`):** Flask. Registro, inicio de sesión, inscripciones, perfil y panel de administración.
- **API (`backend_api/`):** FastAPI. Consulta y edición de cursos y usuarios en JSON, con documentación automática en `/docs`.
- **Datos (`database/`):** MySQL, con el esquema y datos de ejemplo.

## Cómo ejecutarla

```bash
pip install -r requirements.txt
cp .env.example .env   # rellena usuario, contraseña y SECRET_KEY
mysql -e "CREATE DATABASE efiwii CHARACTER SET utf8mb4"
mysql --default-character-set=utf8mb4 efiwii < database/schema.sql
mysql --default-character-set=utf8mb4 efiwii < database/seed_data.sql
uvicorn backend_api.main:app --port 8000
python frontend_app/app.py   # en otra terminal
```

Abre `http://localhost:5000`. Usuarios de ejemplo, todos con contraseña `1234`: `super@admin.com`, `admin@admin.com` y `pepe@correo.com`.

## Límites

Es un proyecto para aprender, no para usar con datos reales. La API no pide autenticación y las contraseñas se guardan con SHA-256 sin sal.
