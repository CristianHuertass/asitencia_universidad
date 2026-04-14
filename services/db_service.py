"""
CAPA DE PERSISTENCIA — db_service.py
Responsabilidad: Toda interacción con SQLite.
"""
 
import sqlite3
from datetime import datetime
from pathlib import Path
 
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH  = DATA_DIR / "asistencia.db"
 
 
def _get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
 
 
# ─── Esquema ───────────────────────────────────────────────────────────────────
 
def init_db() -> None:
    """
    Crea las tablas si no existen.
 
    Tablas:
        estudiantes    — datos + hash bcrypt del PIN
        asistencia_log — registro de cada marcación con timestamp exacto
    """
    conn = _get_connection()
    with conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre     TEXT    NOT NULL,
                codigo     TEXT    NOT NULL UNIQUE,
                carrera    TEXT,
                pin_hash   TEXT    NOT NULL,
                creado_en  TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
            );
 
            CREATE TABLE IF NOT EXISTS asistencia_log (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                estudiante_id INTEGER NOT NULL,
                timestamp     TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
                metodo        TEXT    NOT NULL DEFAULT 'PIN',
                FOREIGN KEY (estudiante_id) REFERENCES estudiantes(id)
            );
        """)
    conn.close()
 
 
# ─── Estudiantes ───────────────────────────────────────────────────────────────
 
def registrar_estudiante(nombre: str, codigo: str, carrera: str, pin_hash: str) -> int:
    """
    Persiste un nuevo estudiante con su PIN hasheado.
 
    Raises:
        ValueError: si el código ya existe.
    """
    conn = _get_connection()
    try:
        with conn:
            cur = conn.execute(
                """INSERT INTO estudiantes (nombre, codigo, carrera, pin_hash)
                   VALUES (?, ?, ?, ?)""",
                (nombre, codigo, carrera, pin_hash)
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError(f"El código '{codigo}' ya está registrado.")
    finally:
        conn.close()
 
 
def obtener_estudiante_por_codigo(codigo: str) -> dict | None:
    """Busca un estudiante por código. Devuelve None si no existe."""
    conn = _get_connection()
    row = conn.execute(
        "SELECT id, nombre, codigo, carrera, pin_hash FROM estudiantes WHERE codigo = ?",
        (codigo,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None
 
 
def obtener_todos_estudiantes() -> list[dict]:
    conn = _get_connection()
    rows = conn.execute(
        "SELECT id, nombre, codigo, carrera, creado_en FROM estudiantes ORDER BY nombre"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
 
 
def existe_codigo(codigo: str) -> bool:
    conn = _get_connection()
    r = conn.execute("SELECT 1 FROM estudiantes WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return r is not None
 
 
def eliminar_estudiante(estudiante_id: int) -> None:
    conn = _get_connection()
    with conn:
        conn.execute("DELETE FROM asistencia_log WHERE estudiante_id = ?", (estudiante_id,))
        conn.execute("DELETE FROM estudiantes WHERE id = ?", (estudiante_id,))
    conn.close()
 
 
# ─── Asistencia ────────────────────────────────────────────────────────────────
 
def registrar_asistencia(estudiante_id: int) -> str:
    """Inserta un log de asistencia y devuelve el timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = _get_connection()
    with conn:
        conn.execute(
            "INSERT INTO asistencia_log (estudiante_id, timestamp) VALUES (?, ?)",
            (estudiante_id, timestamp)
        )
    conn.close()
    return timestamp
 
 
def ya_marco_hoy(estudiante_id: int) -> bool:
    """Evita duplicados: True si el estudiante ya marcó asistencia hoy."""
    conn = _get_connection()
    r = conn.execute(
        """SELECT 1 FROM asistencia_log
           WHERE estudiante_id = ? AND DATE(timestamp) = DATE('now','localtime')""",
        (estudiante_id,)
    ).fetchone()
    conn.close()
    return r is not None
 
 
def obtener_logs(fecha: str | None = None) -> list[dict]:
    """Devuelve logs de asistencia, opcionalmente filtrados por fecha YYYY-MM-DD."""
    conn = _get_connection()
    base = """
        SELECT e.nombre, e.codigo, e.carrera, a.timestamp, a.metodo
        FROM asistencia_log a
        JOIN estudiantes e ON e.id = a.estudiante_id
        {where}
        ORDER BY a.timestamp DESC
    """
    if fecha:
        rows = conn.execute(base.format(where="WHERE DATE(a.timestamp) = ?"), (fecha,)).fetchall()
    else:
        rows = conn.execute(base.format(where="")).fetchall()
    conn.close()
    return [dict(r) for r in rows]
 
 
def conteo_asistencia_por_estudiante() -> list[dict]:
    """Resumen: cuántas veces asistió cada estudiante."""
    conn = _get_connection()
    rows = conn.execute("""
        SELECT e.nombre, e.codigo, e.carrera, COUNT(a.id) as total
        FROM estudiantes e
        LEFT JOIN asistencia_log a ON a.estudiante_id = e.id
        GROUP BY e.id
        ORDER BY total DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]