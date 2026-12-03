"""
L3 · Firmas digitales con Ed25519 — Ejemplo RESUELTO
====================================================
Criptografía ASIMÉTRICA: cada participante tiene un PAR de llaves.

- La llave PRIVADA (secreta) sirve para FIRMAR.
- La llave PÚBLICA (se comparte) sirve para VERIFICAR la firma.

Una firma válida demuestra tres cosas: quién firmó (autenticidad), que
el mensaje no cambió (integridad) y que el firmante no puede negar
haberlo firmado (no repudio). Ojo: firmar NO cifra; el mensaje sigue
siendo público.

Se usa Ed25519 (EdDSA, RFC 8032; aprobado en NIST FIPS 186-5). Bitcoin y
Ethereum usan ECDSA sobre la curva secp256k1 y otras redes usan Ed25519;
la idea es la misma.

Ejecutar:  python -m laboratorios.firmas.ejemplo
"""

from Crypto.PublicKey import ECC
from Crypto.Signature import eddsa


def generar_par():
    """
    Genera un par de llaves Ed25519.

    Returns:
        (llave_privada, llave_publica_bytes): la privada es un objeto de
        PyCryptodome; la pública se entrega como 32 bytes (formato raw).
    """
    llave_privada = ECC.generate(curve="Ed25519")
    llave_publica = llave_privada.public_key().export_key(format="raw")
    return llave_privada, llave_publica


def llave_desde_semilla(semilla: bytes):
    """Reconstruye un par a partir de una semilla de 32 bytes (útil para pruebas)."""
    llave_privada = eddsa.import_private_key(semilla)
    return llave_privada, llave_privada.public_key().export_key(format="raw")


def firmar(llave_privada, mensaje: bytes) -> bytes:
    """Firma `mensaje` con la llave privada. La firma Ed25519 mide 64 bytes."""
    return eddsa.new(llave_privada, "rfc8032").sign(mensaje)


def verificar_firma(llave_publica: bytes, mensaje: bytes, firma: bytes) -> bool:
    """
    True si `firma` es una firma válida de `mensaje` hecha con la llave
    privada que corresponde a `llave_publica` (32 bytes). Nunca lanza
    excepción: cualquier problema (firma alterada, llave mal formada) → False.
    """
    try:
        publica = eddsa.import_public_key(llave_publica)
        eddsa.new(publica, "rfc8032").verify(mensaje, firma)
        return True
    except (ValueError, TypeError):
        return False


def demo():
    print("=" * 64)
    print("  L3 · Firmas digitales Ed25519")
    print("=" * 64)

    privada_ana, publica_ana = generar_par()
    _, publica_eva = generar_par()
    print(f"\n  Llave pública de Ana ({len(publica_ana)} bytes): {publica_ana.hex()}")

    mensaje = "Ana transfiere 5 BCY a Bruno".encode()
    firma = firmar(privada_ana, mensaje)
    print(f"  Firma ({len(firma)} bytes): {firma.hex()[:64]}…")

    casos = [
        ("mensaje original, llave de Ana", publica_ana, mensaje, firma),
        ("mensaje alterado (50 BCY)", publica_ana, "Ana transfiere 50 BCY a Bruno".encode(), firma),
        ("verificando con la llave de Eva", publica_eva, mensaje, firma),
    ]
    print()
    resultados = []
    for descripcion, publica, msg, f in casos:
        ok = verificar_firma(publica, msg, f)
        resultados.append(ok)
        print(f"  {descripcion:<34} → {'✅ válida' if ok else '❌ inválida'}")
    return resultados


if __name__ == "__main__":
    demo()
