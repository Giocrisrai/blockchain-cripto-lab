"""
L1 · Propiedades de las funciones hash — Ejemplo RESUELTO
==========================================================
Muestra, con SHA-256 (NIST FIPS 180-4):

- determinismo y tamaño fijo de la salida,
- efecto avalancha: un cambio mínimo en la entrada cambia ~50% de los bits,
- cómo medir cuántos bits cambian (distancia de Hamming).

Ejecutar:  python -m laboratorios.hash.ejemplo
"""

import hashlib


def sha256_hex(datos: bytes) -> str:
    """SHA-256 de `datos` como texto hexadecimal (64 caracteres = 256 bits)."""
    return hashlib.sha256(datos).hexdigest()


def a_bits(hex_hash: str) -> str:
    """Convierte un hash hexadecimal a su cadena de bits ('0101...')."""
    return bin(int(hex_hash, 16))[2:].zfill(len(hex_hash) * 4)


def bits_distintos(hash1: str, hash2: str) -> int:
    """
    Distancia de Hamming entre dos hashes hexadecimales del mismo largo:
    cuántas posiciones de bit son distintas.

    Truco: a XOR b tiene un 1 exactamente donde a y b difieren.
    """
    if len(hash1) != len(hash2):
        raise ValueError("Los hashes deben tener el mismo largo")
    return (int(hash1, 16) ^ int(hash2, 16)).bit_count()


def demo():
    print("=" * 64)
    print("  L1 · Propiedades de SHA-256")
    print("=" * 64)

    # 1. Determinismo y tamaño fijo
    for texto in ["", "Hola", "Hola Blockchain", "x" * 10_000]:
        h = sha256_hex(texto.encode("utf-8"))
        etiqueta = texto if len(texto) < 20 else f"{texto[:10]}… ({len(texto)} caracteres)"
        print(f"  {etiqueta!r:<34} → {h[:16]}…  ({len(h) * 4} bits)")
    print("  Misma entrada, mismo hash:", sha256_hex(b"Hola") == sha256_hex(b"Hola"))

    # 2. Efecto avalancha: cambiar UNA letra
    h1 = sha256_hex(b"Hola Blockchain")
    h2 = sha256_hex(b"hola Blockchain")
    d = bits_distintos(h1, h2)
    print("\n  'Hola Blockchain' vs 'hola Blockchain' (difieren en 1 bit: H=0x48, h=0x68)")
    print(f"  {h1}\n  {h2}")
    print(f"  Bits distintos: {d} de 256 ({100 * d / 256:.1f} %). Lo esperado es ~50 %.")
    return d


if __name__ == "__main__":
    demo()
