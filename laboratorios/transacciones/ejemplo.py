"""
L5 · Transacciones firmadas (opcional) — Ejemplo RESUELTO
=========================================================
Une lo visto en L3 (firmas) y L4 (cadena): una transacción es un mensaje
firmado por quien envía los fondos. Cualquiera puede verificar la firma
con la llave pública del emisor, pero solo el dueño de la llave privada
puede crearla.

Modelo didáctico "de cuentas" (parecido a Ethereum, más simple):
- Las cuentas se identifican por la llave pública en hexadecimal.
- Cada transacción lleva un `nonce` (contador del emisor: 0, 1, 2, ...)
  para que una transacción ya aplicada no pueda volver a enviarse
  (ataque de repetición o "replay").

Bitcoin usa otro modelo (UTXO: salidas no gastadas), pero la firma cumple
el mismo papel: autorizar el gasto.

Ejecutar:  python -m laboratorios.transacciones.ejemplo
"""

import json
from dataclasses import dataclass, replace

from laboratorios.firmas.ejemplo import firmar, generar_par, verificar_firma


@dataclass(frozen=True)
class Transaccion:
    emisor: str  # llave pública del emisor (hex)
    receptor: str  # llave pública del receptor (hex)
    monto: int
    nonce: int
    firma: str = ""  # firma Ed25519 (hex) sobre mensaje()

    def mensaje(self) -> bytes:
        """Lo que se firma: todos los campos excepto la firma, en JSON canónico."""
        return json.dumps(
            {
                "emisor": self.emisor,
                "receptor": self.receptor,
                "monto": self.monto,
                "nonce": self.nonce,
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")


def crear_transaccion(
    llave_privada, emisor: str, receptor: str, monto: int, nonce: int
) -> Transaccion:
    """Crea y firma una transacción. `emisor` debe ser la llave pública de `llave_privada`."""
    tx = Transaccion(emisor, receptor, monto, nonce)
    return replace(tx, firma=firmar(llave_privada, tx.mensaje()).hex())


def firma_valida(tx: Transaccion) -> bool:
    """True si la firma corresponde al emisor y al contenido de la transacción."""
    try:
        return verificar_firma(bytes.fromhex(tx.emisor), tx.mensaje(), bytes.fromhex(tx.firma))
    except ValueError:  # emisor o firma que no son hex
        return False


def demo():
    print("=" * 64)
    print("  L5 · Transacciones firmadas")
    print("=" * 64)
    privada_ana, publica_ana = generar_par()
    _, publica_bruno = generar_par()
    ana, bruno = publica_ana.hex(), publica_bruno.hex()

    tx = crear_transaccion(privada_ana, ana, bruno, 5, nonce=0)
    print(f"\n  Ana → Bruno, 5 BCY, nonce 0. Firma: {tx.firma[:32]}…")
    print(f"  ¿Firma válida? {firma_valida(tx)}")

    alterada = replace(tx, monto=500)
    print(
        f"\n  Mallory cambia el monto a 500 sin volver a firmar → ¿válida? {firma_valida(alterada)}"
    )

    desviada = replace(tx, receptor="ab" * 32)
    print(f"  Mallory cambia el receptor                       → ¿válida? {firma_valida(desviada)}")
    return firma_valida(tx), firma_valida(alterada), firma_valida(desviada)


if __name__ == "__main__":
    demo()
