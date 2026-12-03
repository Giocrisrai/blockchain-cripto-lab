"""
L3 · Firmas digitales — EJERCICIO: direcciones y verificación
=============================================================
En una blockchain no se publica tu nombre: se usa una DIRECCIÓN derivada
de tu llave pública mediante hashes. En este laboratorio usamos un
formato didáctico (no es el de ninguna red real):

    cuerpo    = primeros 20 bytes de SHA-256(llave_publica)
    control   = primeros 4 bytes de SHA-256(SHA-256(cuerpo))
    dirección = "bcy" + (cuerpo + control) en hexadecimal minúscula

    → "bcy" seguido de 48 caracteres hex (51 caracteres en total).

El código de control (checksum) permite detectar errores de tipeo antes
de enviar fondos a una dirección equivocada. Bitcoin hace algo parecido
(HASH160 + Base58Check o Bech32) y Ethereum toma los últimos 20 bytes de
Keccak-256 de la llave pública.

Completa los TODO y BORRA cada `raise NotImplementedError`. Valida con:

    uv run pytest tests/test_l3_firmas.py
"""

import hashlib

from laboratorios.firmas.ejemplo import verificar_firma

PREFIJO = "bcy"


def derivar_direccion(llave_publica: bytes) -> str:
    """Calcula la dirección de una llave pública (32 bytes) según el formato de arriba."""
    # TODO 1
    raise NotImplementedError("derivar_direccion(): TODO 1")


def direccion_valida(direccion: str) -> bool:
    """
    True si `direccion` tiene el formato correcto Y su código de control
    coincide. Nunca lanza excepción: ante cualquier problema retorna False
    (prefijo distinto, largo incorrecto, caracteres que no son hex, control
    que no coincide).

    Nota: no necesita la llave pública; solo revisa la consistencia interna.
    """
    # TODO 2
    raise NotImplementedError("direccion_valida(): TODO 2")


def quien_firmo(mensaje: bytes, firma: bytes, directorio: dict[str, bytes]) -> str | None:
    """
    `directorio` asocia nombres con llaves públicas, p. ej.
    {"ana": b"...", "bruno": b"..."}. Retorna el nombre de quien firmó
    `mensaje`, o None si la firma no corresponde a nadie del directorio.

    Usa verificar_firma() del ejemplo resuelto.
    """
    # TODO 3
    raise NotImplementedError("quien_firmo(): TODO 3")
