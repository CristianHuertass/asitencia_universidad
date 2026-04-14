
"""
PRUEBAS UNITARIAS — test_unitarias.py
Prueban funciones individuales de forma aislada, sin base de datos real.
 
Ejecutar:
    python -m pytest tests/test_unitarias.py -v
"""
 
import pytest
from services import pin_service as ps
 
 
# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA UNITARIA 1 — Validación de formato del PIN
# Verifica que pin_service.validar_pin() rechace entradas inválidas
# y acepte PINs correctos sin tocar ninguna base de datos.
# ══════════════════════════════════════════════════════════════════════════════


class TestValidarPin:
 
    def test_pin_valido_es_aceptado(self):
        """Un PIN de 6 dígitos distintos debe ser válido."""
        valido, mensaje = ps.validar_pin("482910")
        assert valido is True
        assert mensaje == "OK"
 
    def test_pin_vacio_es_rechazado(self):
        """Un PIN vacío debe ser rechazado."""
        valido, mensaje = ps.validar_pin("")
        assert valido is False
        assert "vacío" in mensaje.lower()
 
    def test_pin_con_letras_es_rechazado(self):
        """Un PIN con letras no debe pasar la validación."""
        valido, mensaje = ps.validar_pin("12ab56")
        assert valido is False
        assert "número" in mensaje.lower() or "digit" in mensaje.lower()
 
    def test_pin_corto_es_rechazado(self):
        """Un PIN de menos de 6 dígitos debe ser rechazado."""
        valido, mensaje = ps.validar_pin("1234")
        assert valido is False
        assert "6" in mensaje
 
    def test_pin_largo_es_rechazado(self):
        """Un PIN de más de 6 dígitos debe ser rechazado."""
        valido, mensaje = ps.validar_pin("1234567")
        assert valido is False
        assert "6" in mensaje
 
    def test_pin_todos_iguales_es_rechazado(self):
        """Un PIN como 111111 no debe ser permitido."""
        valido, mensaje = ps.validar_pin("111111")
        assert valido is False
        assert "iguales" in mensaje.lower()
 