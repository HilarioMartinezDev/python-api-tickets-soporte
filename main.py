import sqlite3
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="API de Tickets de Soporte Técnico",
    description="API REST para gestión de tickets con FastAPI y SQLite.",
    version="1.0.0",
)

DB_NAME = "tickets.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            prioridad TEXT NOT NULL DEFAULT 'media',
            estado TEXT NOT NULL DEFAULT 'abierto'
        )
    """)
    conn.commit()
    conn.close()


init_db()


class TicketCreate(BaseModel):
    titulo: str
    descripcion: str
    prioridad: str = "media"  # baja, media, alta


class TicketUpdate(BaseModel):
    titulo: Optional[str] = None
    descripcion: Optional[str] = None
    prioridad: Optional[str] = None
    estado: Optional[str] = None  # abierto, en_progreso, cerrado


@app.get("/")
def inicio():
    return {"mensaje": "API de Tickets de Soporte funcionando correctamente"}


@app.post("/tickets", status_code=201)
def crear_ticket(ticket: TicketCreate):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO tickets (titulo, descripcion, prioridad, estado) VALUES (?, ?, ?, 'abierto')",
        (ticket.titulo, ticket.descripcion, ticket.prioridad),
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    fila = conn.execute("SELECT * FROM tickets WHERE id = ?", (nuevo_id,)).fetchone()
    conn.close()
    return dict(fila)


@app.get("/tickets")
def listar_tickets():
    conn = get_connection()
    filas = conn.execute("SELECT * FROM tickets").fetchall()
    conn.close()
    return [dict(fila) for fila in filas]


@app.get("/tickets/{ticket_id}")
def obtener_ticket(ticket_id: int):
    conn = get_connection()
    fila = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    conn.close()
    if not fila:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")
    return dict(fila)


@app.put("/tickets/{ticket_id}")
def actualizar_ticket(ticket_id: int, datos: TicketUpdate):
    conn = get_connection()
    fila = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if not fila:
        conn.close()
        raise HTTPException(status_code=404, detail="Ticket no encontrado")

    actual = dict(fila)
    nuevo_titulo = datos.titulo if datos.titulo is not None else actual["titulo"]
    nueva_descripcion = datos.descripcion if datos.descripcion is not None else actual["descripcion"]
    nueva_prioridad = datos.prioridad if datos.prioridad is not None else actual["prioridad"]
    nuevo_estado = datos.estado if datos.estado is not None else actual["estado"]

    conn.execute(
        """
        UPDATE tickets
        SET titulo = ?, descripcion = ?, prioridad = ?, estado = ?
        WHERE id = ?
        """,
        (nuevo_titulo, nueva_descripcion, nueva_prioridad, nuevo_estado, ticket_id),
    )
    conn.commit()
    actualizado = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    conn.close()
    return dict(actualizado)


@app.delete("/tickets/{ticket_id}")
def eliminar_ticket(ticket_id: int):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Ticket no encontrado")
    return {"mensaje": f"Ticket {ticket_id} eliminado correctamente"}