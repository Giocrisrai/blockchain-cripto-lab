"""
L4 · Cadena de bloques mínima — EJERCICIO: prueba de trabajo y validación
=========================================================================
Prueba de trabajo (proof of work, Nakamoto 2008, inspirada en Hashcash):
para agregar un bloque hay que encontrar un `nonce` tal que el hash del
bloque cumpla la dificultad. Encontrarlo exige muchos intentos; verificarlo
exige un solo hash. Con dificultad d (ceros hex) se necesitan en promedio
16^d intentos: cada cero adicional multiplica el trabajo por 16.

Completa los TODO y BORRA cada `raise NotImplementedError`. Valida con:

    uv run pytest tests/test_l4_cadena.py
"""

from laboratorios.cadena.ejemplo import HASH_CERO, Bloque, cumple_dificultad


def minar(bloque: Bloque, dificultad: int) -> Bloque:
    """
    Busca un nonce (probando 0, 1, 2, ...) hasta que bloque.calcular_hash()
    cumpla la dificultad. Deja en el bloque el nonce encontrado y su hash
    (bloque.nonce y bloque.hash) y retorna el mismo bloque.

    Lanza ValueError si la dificultad es negativa.
    """
    # TODO 1
    raise NotImplementedError("minar(): TODO 1")


def primer_bloque_invalido(cadena: list[Bloque], dificultad: int) -> int | None:
    """
    Recorre la cadena y retorna el ÍNDICE (posición en la lista) del primer
    bloque inválido, o None si toda la cadena es válida.

    Un bloque en la posición i es válido si:
      1. bloque.indice == i
      2. bloque.hash == bloque.calcular_hash()   (nadie alteró su contenido)
      3. si i == 0: bloque.hash_anterior == HASH_CERO
         si i > 0:  bloque.hash_anterior == cadena[i - 1].hash
      4. si i > 0:  cumple_dificultad(bloque.hash, dificultad)
         (el génesis queda exento de la prueba de trabajo)

    Una cadena vacía se considera inválida: retorna 0.
    """
    # TODO 2
    raise NotImplementedError("primer_bloque_invalido(): TODO 2")


def cadena_valida(cadena: list[Bloque], dificultad: int) -> bool:
    """Ya está resuelta: depende de primer_bloque_invalido()."""
    return primer_bloque_invalido(cadena, dificultad) is None
