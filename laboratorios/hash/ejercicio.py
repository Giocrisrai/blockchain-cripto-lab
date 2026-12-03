"""
L1 · Propiedades de las funciones hash — EJERCICIO
===================================================
Completa los TODO. En cada función, BORRA la línea `raise NotImplementedError`
cuando la termines. Valida con:

    uv run pytest tests/test_l1_hash.py        (o: python -m pytest tests/test_l1_hash.py)

Puedes usar las funciones del ejemplo resuelto (ya importadas abajo).
"""

from laboratorios.hash.ejemplo import bits_distintos, sha256_hex


def voltear_bit(datos: bytes, posicion: int) -> bytes:
    """
    Retorna una copia de `datos` con UN bit invertido.

    La posición se cuenta desde 0, de izquierda a derecha y byte por byte:
    los bits 0..7 son el primer byte (el bit 0 es el más significativo,
    valor 0b1000_0000), los bits 8..15 el segundo byte, etc.

    Ejemplo: voltear_bit(b"\\x00", 0) == b"\\x80"
             voltear_bit(b"\\x00\\x00", 15) == b"\\x00\\x01"

    Lanza IndexError si la posición no existe (negativa o >= 8 * len(datos)).

    Pistas: bytearray(datos) es modificable; posicion // 8 da el byte y
    posicion % 8 el bit dentro de ese byte; x ^ m invierte los bits de m.
    """
    # TODO 1
    raise NotImplementedError("voltear_bit(): TODO 1")


def promedio_avalancha(mensaje: bytes, cantidad: int = 64) -> float:
    """
    Mide el efecto avalancha de SHA-256 sobre `mensaje`.

    Para cada posición i = 0, 1, ..., cantidad-1: invierte el bit i del
    mensaje, calcula el SHA-256 del original y del modificado, y cuenta
    cuántos bits del hash cambiaron. Retorna el PORCENTAJE promedio
    (0 a 100) de bits del hash que cambiaron.

    Para SHA-256 el resultado debería estar cerca de 50.
    Lanza ValueError si `cantidad` es mayor que el número de bits del mensaje.
    """
    # TODO 2: usa voltear_bit, sha256_hex y bits_distintos.
    raise NotImplementedError("promedio_avalancha(): TODO 2")


def buscar_colision_truncada(bits: int) -> tuple[bytes, bytes]:
    """
    Encuentra dos mensajes DISTINTOS cuyos SHA-256 coinciden en los
    primeros `bits` bits (con `bits` múltiplo de 4, o sea en los primeros
    bits // 4 caracteres hexadecimales).

    Así se ve por qué el tamaño de la salida importa: por la paradoja del
    cumpleaños, con un hash de n bits basta probar del orden de 2^(n/2)
    mensajes para encontrar una colisión. Con 24 bits bastan unas 5 000
    pruebas en promedio; con los 256 bits completos serían unas 2^128.

    Estrategia sugerida: genera mensajes b"msg-0", b"msg-1", ... y guarda
    en un diccionario {prefijo_del_hash: mensaje}. Cuando un prefijo ya
    esté en el diccionario, encontraste la colisión.

    Lanza ValueError si `bits` no es múltiplo de 4 o no está entre 4 y 40.
    """
    # TODO 3
    raise NotImplementedError("buscar_colision_truncada(): TODO 3")
