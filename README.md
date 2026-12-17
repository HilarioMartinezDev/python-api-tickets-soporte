# API de Tickets de Soporte Técnico

API REST desarrollada con **Python**, **FastAPI** y **SQLite** para la gestión de tickets de soporte técnico (CRUD completo).

## Endpoints principales
- `GET /` — Verificar estado de la API
- `POST /tickets` — Crear un nuevo ticket
- `GET /tickets` — Listar todos los tickets
- `GET /tickets/{ticket_id}` — Obtener un ticket por ID
- `PUT /tickets/{ticket_id}` — Actualizar un ticket
- `DELETE /tickets/{ticket_id}` — Eliminar un ticket

## Cómo ejecutarlo localmente
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload

Luego abre `http://127.0.0.1:8000/docs` en tu navegador.