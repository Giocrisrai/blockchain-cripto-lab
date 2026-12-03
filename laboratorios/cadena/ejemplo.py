"""
L4 · Cadena de bloques mínima — Ejemplo RESUELTO
================================================
Cada bloque guarda el hash del bloque anterior. Si alguien modifica un
bloque antiguo, su hash cambia y el enlace con el bloque siguiente se
rompe. Esto es lo que hace que la cadena sea "a prueba de manipulación"
(tamper-evident): modificar es posible, pero no pasa inadvertido.

Este ejemplo arma la estructura SIN prueba de trabajo. En el ejercicio
agregarás la minería (prueba de trabajo) y la validación de la cadena.

Simplificaciones didácticas respecto de Bitcoin:
- El hash se calcula sobre un JSON canónico del bloque, no sobre una
  cabecera binaria de 80 bytes con doble SHA-256.
- Los datos son una lista de textos, en vez de transacciones con su
  raíz de Merkle.
- La dificultad es "el hash empieza con N ceros hexadecimales"; Bitcoin
  exige que el hash, como número, sea menor que un objetivo (target).

Ejecutar:  python -m laboratorios.cadena.ejemplo
"""

import hashlib
import json
import time
from dataclasses import dataclass, field

HASH_CERO = "0" * 64  # "hash anterior" del bloque génesis


@dataclass
class Bloque:
    indice: int
    marca_tiempo: float
    datos: list[str]
    hash_anterior: str
    nonce: int = 0
    hash: str = field(default="", compare=False)

    def contenido(self) -> bytes:
        """Serialización canónica de todo el bloque EXCEPTO su propio hash."""
        return json.dumps(
            {
                "indice": self.indice,
                "marca_tiempo": self.marca_tiempo,
                "datos": self.datos,
                "hash_anterior": self.hash_anterior,
                "nonce": self.nonce,
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")

    def calcular_hash(self) -> str:
        """SHA-256 del contenido del bloque (incluye el nonce)."""
        return hashlib.sha256(self.contenido()).hexdigest()


def crear_genesis(marca_tiempo: float | None = None) -> Bloque:
    """Primer bloque de la cadena: índice 0 y hash anterior de puros ceros."""
    t = time.time() if marca_tiempo is None else marca_tiempo
    genesis = Bloque(0, t, ["Bloque génesis"], HASH_CERO)
    genesis.hash = genesis.calcular_hash()
    return genesis


def nuevo_bloque(anterior: Bloque, datos: list[str], marca_tiempo: float | None = None) -> Bloque:
    """Crea el bloque siguiente a `anterior` (todavía sin minar: nonce = 0)."""
    t = time.time() if marca_tiempo is None else marca_tiempo
    bloque = Bloque(anterior.indice + 1, t, list(datos), anterior.hash)
    bloque.hash = bloque.calcular_hash()
    return bloque


def cumple_dificultad(hash_hex: str, dificultad: int) -> bool:
    """True si el hash empieza con `dificultad` ceros hexadecimales."""
    return hash_hex.startswith("0" * dificultad)


def enlaces_correctos(cadena: list[Bloque]) -> bool:
    """Revisión parcial: ¿cada bloque apunta al hash del anterior?"""
    return all(cadena[i].hash_anterior == cadena[i - 1].hash for i in range(1, len(cadena)))


def mostrar(cadena: list[Bloque]) -> None:
    for b in cadena:
        print(
            f"  #{b.indice}  anterior={b.hash_anterior[:10]}…  hash={b.hash[:10]}…  "
            f"nonce={b.nonce:<6} datos={b.datos}"
        )


def demo():
    print("=" * 72)
    print("  L4 · Cadena de bloques mínima (sin prueba de trabajo)")
    print("=" * 72)
    cadena = [crear_genesis()]
    for datos in (["Ana→Bruno 5"], ["Bruno→Carla 2", "Carla→Diego 1"], ["Diego→Ana 3"]):
        cadena.append(nuevo_bloque(cadena[-1], datos))
    mostrar(cadena)
    print(f"\n  ¿Enlaces correctos? {enlaces_correctos(cadena)}")

    print("\n  Mallory modifica el bloque #1 y recalcula su hash…")
    cadena[1].datos = ["Ana→Mallory 500"]
    cadena[1].hash = cadena[1].calcular_hash()
    mostrar(cadena)
    print(f"\n  ¿Enlaces correctos? {enlaces_correctos(cadena)}  ← el bloque #2 ya no coincide")
    print("  Sin prueba de trabajo, Mallory podría recalcular TODOS los bloques siguientes")
    print("  en milisegundos. La prueba de trabajo (ejercicio) hace que eso sea costoso.")
    return cadena


if __name__ == "__main__":
    demo()
