"""
L2 · Árbol de Merkle — EJERCICIO: prueba de inclusión
=====================================================
Un nodo liviano (por ejemplo, una billetera en un celular) no descarga
todas las transacciones del bloque: solo conoce la raíz de Merkle. Para
convencerlo de que una transacción está en el bloque, alguien le envía
una PRUEBA DE INCLUSIÓN: los hashes "hermanos" del camino que va desde
la hoja hasta la raíz. Con n transacciones la prueba tiene unos log2(n)
hashes en vez de n.

Formato de la prueba: lista de pares (lado, hash_hermano), desde la hoja
hacia la raíz. `lado` dice dónde está el HERMANO:
    "izq"  → el hermano va a la izquierda:  hash_nodo(hermano, actual)
    "der"  → el hermano va a la derecha:    hash_nodo(actual, hermano)

Ejemplo con 4 transacciones [a, b, c, d] y la transacción c (índice 2):

                 raíz
              /        \\
          n01            n23
         /   \\          /   \\
       ha     hb      hc     hd

    prueba = [("der", hd), ("izq", n01)]

Completa los TODO y BORRA cada `raise NotImplementedError`. Valida con:

    uv run pytest tests/test_l2_merkle.py
"""

from laboratorios.merkle.ejemplo import hash_hoja, hash_nodo, niveles_merkle, raiz_merkle


def prueba_inclusion(transacciones: list[str], indice: int) -> list[tuple[str, str]]:
    """
    Construye la prueba de inclusión de transacciones[indice].

    Lanza IndexError si el índice no corresponde a una transacción
    (negativo o >= len(transacciones)).

    Pistas: usa niveles_merkle(transacciones). En cada nivel (salvo el de
    la raíz) el hermano del nodo en la posición i está en i ^ 1 (si i es
    par, i + 1; si es impar, i - 1). Para subir un nivel: i // 2.
    """
    # TODO 1
    raise NotImplementedError("prueba_inclusion(): TODO 1")


def verificar_inclusion(transaccion: str, prueba: list[tuple[str, str]], raiz: str) -> bool:
    """
    Verifica, SIN conocer las demás transacciones, que `transaccion`
    pertenece al árbol cuya raíz es `raiz`.

    Parte de hash_hoja(transaccion), combina con cada hermano según su
    lado y compara el resultado con `raiz`. Retorna True o False (si un
    lado no es "izq" ni "der", retorna False).
    """
    # TODO 2
    raise NotImplementedError("verificar_inclusion(): TODO 2")
