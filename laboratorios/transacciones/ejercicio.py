"""
L5 · Transacciones firmadas (opcional) — EJERCICIO: aplicar un bloque
=====================================================================
Un nodo que recibe un bloque aplica sus transacciones EN ORDEN sobre los
saldos actuales y descarta las inválidas.

Completa el TODO y BORRA el `raise NotImplementedError`. Valida con:

    uv run pytest tests/test_l5_transacciones.py
"""

from laboratorios.transacciones.ejemplo import Transaccion, firma_valida

# Motivos de rechazo (usa exactamente estos textos)
FIRMA_INVALIDA = "firma inválida"
MONTO_INVALIDO = "monto inválido"
NONCE_INCORRECTO = "nonce incorrecto"
SALDO_INSUFICIENTE = "saldo insuficiente"


def aplicar_transacciones(
    saldos: dict[str, int],
    transacciones: list[Transaccion],
    nonces: dict[str, int] | None = None,
) -> tuple[dict[str, int], list[tuple[Transaccion, str]]]:
    """
    Aplica `transacciones` en orden y retorna (saldos_nuevos, rechazadas).

    - `saldos`: saldo de cada cuenta (llave pública hex). Una cuenta que no
      aparece tiene saldo 0.
    - `nonces`: próximo nonce esperado de cada emisor. Si es None o el
      emisor no aparece, se espera 0.
    - `rechazadas`: lista de (transacción, motivo), en el orden en que
      aparecieron.

    Cada transacción se revisa en este orden y se rechaza con el PRIMER
    motivo que aplique:
      1. FIRMA_INVALIDA      si firma_valida(tx) es False
      2. MONTO_INVALIDO      si el monto no es un entero mayor que 0
      3. NONCE_INCORRECTO    si tx.nonce no es el próximo nonce esperado del emisor
      4. SALDO_INSUFICIENTE  si el emisor no tiene saldo suficiente

    Si es válida: se descuenta el monto al emisor, se suma al receptor y el
    próximo nonce esperado del emisor aumenta en 1.

    No modifiques los diccionarios recibidos: trabaja sobre copias.
    """
    # TODO 1
    raise NotImplementedError("aplicar_transacciones(): TODO 1")
