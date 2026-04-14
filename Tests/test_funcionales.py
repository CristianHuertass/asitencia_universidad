"""
PRUEBAS FUNCIONALES — test_funcionales.py
Prueban flujos completos de extremo a extremo usando una base de datos
temporal en memoria (no toca asistencia.db real).
 
Ejecutar:
    python -m pytest tests/test_funcionales.py -v
"""
 
import pytest
import sqlite3
from unittest.mock import patch, MagicMock
from pathlib import Path
 
from services import pin_service as ps
from services import db_service as db
 
 
# ─── Fixture: DB en memoria ────────────────────────────────────────────────────
 
@pytest.fixture(autouse=True)
def db_temporal(tmp_path, monkeypatch):
    """
    Redirige toda la DB a un archivo temporal por cada test.
    Se elimina automáticamente al terminar el test.
    Garantiza que los tests son independientes entre sí.
    """
    db_temp = tmp_path / "test_asistencia.db"
    monkeypatch.setattr(db, "DB_PATH", db_temp)
    monkeypatch.setattr(db, "DATA_DIR", tmp_path)
    db.init_db()
    yield db_temp
 
 
# ─── Helper ───────────────────────────────────────────────────────────────────
 
def _registrar(nombre="Laura Pérez", codigo="2024-001",
               carrera="Ingeniería", pin="837261") -> int:
    """Registra un estudiante de prueba y devuelve su ID."""
    pin_hash = ps.hashear_pin(pin)
    return db.registrar_estudiante(nombre, codigo, carrera, pin_hash)
 
 
# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA FUNCIONAL 1 — Flujo completo de registro de estudiante
# Simula el proceso completo: ingresar datos → validar PIN → hashear → guardar
# → verificar que quedó en la DB correctamente.
# ══════════════════════════════════════════════════════════════════════════════
 
class TestFlujoRegistro:
 
    def test_registro_exitoso_guarda_en_db(self):
        """Un registro válido debe persistirse y ser recuperable."""
        _registrar()
        estudiante = db.obtener_estudiante_por_codigo("2024-001")
 
        assert estudiante is not None
        assert estudiante["nombre"] == "Laura Pérez"
        assert estudiante["carrera"] == "Ingeniería"
 
    def test_pin_no_se_guarda_en_texto_plano(self):
        """El PIN almacenado en la DB debe ser el hash, nunca el PIN original."""
        pin = "837261"
        _registrar(pin=pin)
        estudiante = db.obtener_estudiante_por_codigo("2024-001")
 
        assert estudiante["pin_hash"] != pin
        assert pin not in estudiante["pin_hash"]
        # El hash bcrypt siempre empieza con $2b$
        assert estudiante["pin_hash"].startswith("$2b$")
 
    def test_codigo_duplicado_lanza_excepcion(self):
        """Registrar dos estudiantes con el mismo código debe fallar."""
        _registrar(codigo="2024-001")
        with pytest.raises(ValueError, match="ya está registrado"):
            _registrar(nombre="Otro Nombre", codigo="2024-001")
 
    def test_multiples_estudiantes_son_independientes(self):
        """Registrar varios estudiantes no debe generar conflictos."""
        _registrar(nombre="Laura",  codigo="2024-001", pin="111222")
        _registrar(nombre="Carlos", codigo="2024-002", pin="333444")
        _registrar(nombre="María",  codigo="2024-003", pin="555666")
 
        todos = db.obtener_todos_estudiantes()
        assert len(todos) == 3
 
    def test_eliminar_estudiante_borra_sus_logs(self):
        """Al eliminar un estudiante, sus registros de asistencia deben borrarse."""
        est_id = _registrar()
        db.registrar_asistencia(est_id)
        db.eliminar_estudiante(est_id)
 
        assert db.obtener_estudiante_por_codigo("2024-001") is None
        logs = db.obtener_logs()
        assert len(logs) == 0