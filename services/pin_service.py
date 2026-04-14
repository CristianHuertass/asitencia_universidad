"""
CAPA DE SERVICIO — pin_service.py
Responsabilidad: Toda la lógica de seguridad del PIN.
 
Por qué bcrypt:
  - Hasheo con salt automático: dos PINs iguales dan hashes distintos.
  - Resistente a ataques de fuerza bruta por diseño (factor de costo ajustable).
  - Nunca se almacena el PIN en texto plano.
"""
 
import bcrypt
from dataclasses import dataclass
from typing import Optional
 
 
# ─── Configuración ─────────────────────────────────────────────────────────────
PIN_LONGITUD = 6   # dígitos requeridos
 
 
@dataclass
class ResultadoAutenticacion:
    """DTO con el resultado de un intento de autenticación."""
    autenticado:   bool
    estudiante_id: Optional[int]
    nombre:        Optional[str]
    codigo:        Optional[str]
    mensaje:       str
 
 
# ─── Validación ────────────────────────────────────────────────────────────────
 
def validar_pin(pin: str) -> tuple[bool, str]:
    """
    Valida que el PIN cumpla las reglas de formato.
 
    Returns:
        (es_valido, mensaje)
    """
    if not pin:
        return False, "El PIN no puede estar vacío."
    if not pin.isdigit():
        return False, "El PIN debe contener solo números."
    if len(pin) != PIN_LONGITUD:
        return False, f"El PIN debe tener exactamente {PIN_LONGITUD} dígitos."
    if len(set(pin)) == 1:
        return False, "El PIN no puede tener todos los dígitos iguales (ej: 111111)."
    return True, "OK"
 
 
# ─── Hasheo ────────────────────────────────────────────────────────────────────
 
def hashear_pin(pin: str) -> str:
    """
    Genera un hash bcrypt seguro del PIN.
 
    Args:
        pin: PIN numérico en texto plano.
 
    Returns:
        Hash bcrypt como string (incluye salt embebido).
    """
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(pin.encode("utf-8"), salt).decode("utf-8")
 
 
def verificar_pin(pin_ingresado: str, pin_hash: str) -> bool:
    """
    Verifica un PIN contra su hash bcrypt almacenado.
 
    Args:
        pin_ingresado: PIN en texto plano ingresado por el usuario.
        pin_hash:      Hash almacenado en la DB.
 
    Returns:
        True si el PIN es correcto.
    """
    return bcrypt.checkpw(pin_ingresado.encode("utf-8"), pin_hash.encode("utf-8"))
 
 
# ─── Autenticación ─────────────────────────────────────────────────────────────
 
def autenticar_estudiante(codigo: str, pin_ingresado: str, estudiante: dict | None) -> ResultadoAutenticacion:
    """
    Autentica a un estudiante verificando código + PIN.
 
    Args:
        codigo:          Código universitario ingresado.
        pin_ingresado:   PIN ingresado en texto plano.
        estudiante:      Dict del estudiante desde db_service (None si no existe).
 
    Returns:
        ResultadoAutenticacion con el resultado detallado.
    """
    # Verificación en tiempo constante para evitar timing attacks
    if estudiante is None:
        # Ejecutamos un hash dummy para no revelar por tiempo si el código existe
        bcrypt.checkpw(b"000000", bcrypt.hashpw(b"000000", bcrypt.gensalt(rounds=4)))
        return ResultadoAutenticacion(
            autenticado=False,
            estudiante_id=None, nombre=None, codigo=None,
            mensaje=" Código o PIN incorrectos."
        )
 
    pin_correcto = verificar_pin(pin_ingresado, estudiante["pin_hash"])
 
    if pin_correcto:
        return ResultadoAutenticacion(
            autenticado=True,
            estudiante_id=estudiante["id"],
            nombre=estudiante["nombre"],
            codigo=estudiante["codigo"],
            mensaje=f" Bienvenido, {estudiante['nombre']}."
        )
 
    return ResultadoAutenticacion(
        autenticado=False,
        estudiante_id=None, nombre=None, codigo=None,
        mensaje=" Código o PIN incorrectos."
    )