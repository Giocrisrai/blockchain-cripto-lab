"""
L2 · Árbol de Merkle — Ejemplo RESUELTO
=======================================
Un árbol de Merkle resume una lista de transacciones en un solo hash, la
RAÍZ. Una blockchain guarda solo la raíz en la cabecera del bloque: si
cualquier transacción cambia, la raíz cambia.

Convenciones de este laboratorio (didácticas):

- Hash: SHA-256, representado en hexadecimal.
- Hoja:  H(0x00 || transacción)        Nodo:  H(0x01 || izquierdo || derecho)
  El prefijo distinto para hojas y nodos (como en RFC 6962) impide hacer
  pasar un nodo interno por una hoja.
- Si un nivel tiene un número impar de nodos, el último se DUPLICA
  (como hace Bitcoin).

Bitcoin usa doble SHA-256 y no usa prefijos; la idea es la misma.

Ejecutar:  python -m laboratorios.merkle.ejemplo
"""

import hashlib

PREFIJO_HOJA = b"\x00"
PREFIJO_NODO = b"\x01"


def hash_hoja(transaccion: str) -> str:
    """Hash de una hoja: SHA-256(0x00 || transacción en UTF-8)."""
    return hashlib.sha256(PREFIJO_HOJA + transaccion.encode("utf-8")).hexdigest()


def hash_nodo(izquierdo: str, derecho: str) -> str:
    """Hash de un nodo interno a partir de los hashes (hex) de sus dos hijos."""
    datos = PREFIJO_NODO + bytes.fromhex(izquierdo) + bytes.fromhex(derecho)
    return hashlib.sha256(datos).hexdigest()


def niveles_merkle(transacciones: list[str]) -> list[list[str]]:
    """
    Construye el árbol completo, nivel por nivel.

    Retorna una lista de niveles: niveles[0] son los hashes de las hojas
    y niveles[-1] == [raíz]. Cada nivel se guarda TAL COMO SE USÓ para
    calcular el siguiente, es decir, con el último nodo ya duplicado si
    el nivel era impar (salvo el nivel de la raíz).

    Ejemplo con 3 transacciones a, b, c:
        niveles[0] = [ha, hb, hc, hc]          (hc duplicado)
        niveles[1] = [h(ha,hb), h(hc,hc)]
        niveles[2] = [raíz]
    """
    if not transacciones:
        raise ValueError("Se necesita al menos una transacción")
    nivel = [hash_hoja(tx) for tx in transacciones]
    niveles = []
    while len(nivel) > 1:
        if len(nivel) % 2 == 1:
            nivel = nivel + [nivel[-1]]
        niveles.append(nivel)
        nivel = [hash_nodo(nivel[i], nivel[i + 1]) for i in range(0, len(nivel), 2)]
    niveles.append(nivel)
    return niveles


def raiz_merkle(transacciones: list[str]) -> str:
    """Raíz de Merkle de una lista de transacciones."""
    return niveles_merkle(transacciones)[-1][0]


def dibujar(transacciones: list[str]) -> None:
    """Imprime el árbol, de la raíz a las hojas (hashes abreviados)."""
    niveles = niveles_merkle(transacciones)
    for profundidad, nivel in enumerate(reversed(niveles)):
        print(f"  nivel {profundidad}: " + "  ".join(h[:8] for h in nivel))


def demo():
    print("=" * 64)
    print("  L2 · Árbol de Merkle")
    print("=" * 64)
    txs = ["Ana→Bruno 5", "Bruno→Carla 2", "Carla→Diego 1", "Diego→Ana 3", "Ana→Eva 4"]
    print(f"\n  {len(txs)} transacciones (5 es impar: se duplica el último nodo)\n")
    dibujar(txs)
    raiz = raiz_merkle(txs)
    print(f"\n  Raíz: {raiz}")

    alteradas = txs.copy()
    alteradas[2] = "Carla→Diego 100"
    raiz2 = raiz_merkle(alteradas)
    print("\n  Se cambia la transacción 2 ('Carla→Diego 1' → 'Carla→Diego 100')")
    print(f"  Raíz: {raiz2}")
    print(f"  ¿Cambió la raíz? {'Sí' if raiz != raiz2 else 'No'}")
    return raiz, raiz2


if __name__ == "__main__":
    demo()
