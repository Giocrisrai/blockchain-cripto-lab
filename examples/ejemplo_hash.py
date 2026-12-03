"""
ejemplo_hash.py — Ejemplo RESUELTO de verificación SHA-256
===========================================================
Referencia para completar verificador_hash.py.
"""

import hashlib
import os
import tempfile


def calcular_hash_archivo(ruta):
    """SHA-256 de un archivo, leyendo en bloques de 4096 bytes."""
    sha256 = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(4096), b""):
            sha256.update(bloque)
    return sha256.hexdigest()


def demo_hash():
    """Demostración del uso de funciones hash SHA-256."""

    print("=" * 60)
    print("  DEMO: Funciones Hash SHA-256")
    print("=" * 60)

    # ── 1. Hash de un string ──
    mensaje1 = "Hola Blockchain"
    hash1 = hashlib.sha256(mensaje1.encode("utf-8")).hexdigest()
    print(f"\n1. Mensaje:  '{mensaje1}'")
    print(f"   SHA-256:  {hash1}")

    # ── 2. Cambiar un solo carácter ──
    mensaje2 = "hola Blockchain"  # 'H' → 'h'
    hash2 = hashlib.sha256(mensaje2.encode("utf-8")).hexdigest()
    print(f"\n2. Mensaje:  '{mensaje2}' (solo cambió H→h)")
    print(f"   SHA-256:  {hash2}")
    print(f"   ¿Iguales? {'Sí' if hash1 == hash2 else 'No — completamente diferente!'}")

    # ── 3. Hash de un archivo ──
    print("\n3. Hash de archivo (lectura por bloques):")

    # Archivos de prueba en un directorio temporal (se borra al terminar)
    with tempfile.TemporaryDirectory() as carpeta:
        contenidos = {
            "a.txt": "Contenido idéntico",
            "b.txt": "Contenido idéntico",
            "c.txt": "Contenido diferente",
        }
        hashes = {}
        for nombre, texto in contenidos.items():
            ruta = os.path.join(carpeta, nombre)
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(texto)
            hashes[nombre] = calcular_hash_archivo(ruta)

    hash_a, hash_b, hash_c = hashes["a.txt"], hashes["b.txt"], hashes["c.txt"]
    print(f"   Archivo A: {hash_a}")
    print(f"   Archivo B: {hash_b} (mismo contenido que A)")
    print(f"   Archivo C: {hash_c} (contenido diferente)")
    print(f"   A == B? {'✅ Sí' if hash_a == hash_b else '❌ No'}")
    print(f"   A == C? {'✅ Sí' if hash_a == hash_c else '❌ No'}")

    # ── 4. Propiedades de las funciones hash ──
    print(f"\n{'=' * 60}")
    print("  Propiedades de SHA-256:")
    print("=" * 60)
    print("  • Determinista:      El mismo input siempre produce el mismo hash.")
    print("  • Efecto avalancha:  Cambiar 1 bit del input cambia ~50% de los bits del hash.")
    print("  • Resistencia a preimagen: dado un hash, es inviable encontrar un input que lo")
    print("                       produzca (no se puede 'deshacer' el hash).")
    print("  • Resistencia a colisiones: las colisiones EXISTEN (hay infinitos inputs y")
    print("                       2^256 salidas), pero encontrar una es inviable en la práctica.")
    print("  • Tamaño fijo:       Siempre 256 bits (64 caracteres hex).")
    print()

    return hash_a, hash_b, hash_c


if __name__ == "__main__":
    demo_hash()
