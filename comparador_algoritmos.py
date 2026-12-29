"""
comparador_algoritmos.py — Comparación AES-256 vs DES
======================================================
BCY0010 · Fundamentos de Blockchain
EA1 · Act 1.1 · Trabajo Autónomo
IL1.2

Descripción:
    Cifra el mismo archivo con AES-256 y DES, comparando tamaños
    de llaves, texto cifrado y tiempos de ejecución. Genera una tabla
    comparativa como evidencia para la Evaluación Formativa 2.

    Los tiempos son el promedio de REPETICIONES cifrados/descifrados:
    medir una sola operación sobre 1 KB da números dominados por ruido.

Uso:
    python comparador_algoritmos.py <archivo.txt>

Autor: <TU NOMBRE>
Fecha: <FECHA>
"""

import os
import sys
import time

from Crypto.Cipher import AES, DES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# ──────────────────────────────────────────────────────────────
# CONSTANTES
# ──────────────────────────────────────────────────────────────
TAMANIO_MAX = 1024  # 1 KB
REPETICIONES = 200  # operaciones promediadas para medir tiempos

# Configuración de cada algoritmo
ALGORITMOS = {
    "AES-256": {
        "cipher_class": AES,
        "key_size": 32,  # 256 bits
        "bits_efectivos": 256,
        "block_size": 16,  # 128 bits
        "mode": AES.MODE_CBC,
    },
    "DES": {
        "cipher_class": DES,
        "key_size": 8,  # 64 bits almacenados, de los cuales 8 son de paridad
        "bits_efectivos": 56,
        "block_size": 8,  # 64 bits
        "mode": DES.MODE_CBC,
    },
}


# ──────────────────────────────────────────────────────────────
# FUNCIONES
# ──────────────────────────────────────────────────────────────


def cifrar_con_algoritmo(plaintext_bytes, nombre_algoritmo, repeticiones=REPETICIONES):
    """
    Cifra un texto usando el algoritmo especificado.

    Args:
        plaintext_bytes (bytes): Texto plano en bytes.
        nombre_algoritmo (str): "AES-256" o "DES".
        repeticiones (int): Cuántas veces se cifra/descifra para promediar el tiempo.

    Returns:
        dict: Resultados del cifrado con métricas.

    Nota: Esta función ya está implementada para ambos algoritmos
          (AES-256 y DES). Ejecútala y analiza los resultados.
    """
    config = ALGORITMOS[nombre_algoritmo]

    # Generar llave del tamaño correcto
    key = get_random_bytes(config["key_size"])

    # Calentamiento: la primera llamada carga código nativo y distorsiona la medición.
    config["cipher_class"].new(key, config["mode"]).encrypt(
        pad(plaintext_bytes, config["block_size"])
    )

    # Medir tiempo de cifrado (promedio de varias repeticiones).
    # Cada repetición crea un cifrador nuevo, con un IV aleatorio nuevo.
    inicio = time.perf_counter()
    for _ in range(repeticiones):
        cipher = config["cipher_class"].new(key, config["mode"])
        padded = pad(plaintext_bytes, config["block_size"])
        ciphertext = cipher.encrypt(padded)
        iv = cipher.iv
    tiempo_cifrado_ms = (time.perf_counter() - inicio) * 1000 / repeticiones

    # Medir tiempo de descifrado (sobre el último texto cifrado)
    inicio_dec = time.perf_counter()
    for _ in range(repeticiones):
        decipher = config["cipher_class"].new(key, config["mode"], iv=iv)
        padded_dec = decipher.decrypt(ciphertext)
        plaintext_dec = unpad(padded_dec, config["block_size"])
    tiempo_descifrado_ms = (time.perf_counter() - inicio_dec) * 1000 / repeticiones

    # Verificar integridad
    integridad = plaintext_bytes == plaintext_dec

    return {
        "algoritmo": nombre_algoritmo,
        "key_size_bytes": config["key_size"],
        "key_size_bits": config["key_size"] * 8,
        "bits_efectivos": config["bits_efectivos"],
        "block_size_bytes": config["block_size"],
        "plaintext_size": len(plaintext_bytes),
        "padded_size": len(padded),
        "ciphertext_size": len(ciphertext),
        "iv_size": len(iv),
        "tiempo_cifrado_ms": tiempo_cifrado_ms,
        "tiempo_descifrado_ms": tiempo_descifrado_ms,
        "integridad": integridad,
    }


def mostrar_tabla_comparativa(resultados):
    """
    Muestra una tabla comparativa entre los algoritmos.

    Args:
        resultados (list): Lista de diccionarios con resultados de cada algoritmo.
    """
    print("\n╔════════════════════════════════════════════════════════════════════╗")
    print("║           TABLA COMPARATIVA — Algoritmos Criptográficos          ║")
    print("╠════════════════════════════════════════════════════════════════════╣")
    print("║                                                                  ║")

    # Encabezado
    print(f"║  {'Aspecto':<30} ", end="")
    for r in resultados:
        print(f"│ {r['algoritmo']:>10} ", end="")
    print("║")
    print(f"║  {'─' * 30} ", end="")
    for _ in resultados:
        print(f"│ {'─' * 10} ", end="")
    print("║")

    # Filas de datos
    filas = [
        ("Tamaño llave (bytes)", "key_size_bytes"),
        ("Tamaño llave (bits)", "key_size_bits"),
        ("Bits efectivos de llave", "bits_efectivos"),
        ("Tamaño bloque (bytes)", "block_size_bytes"),
        ("Tamaño texto plano (bytes)", "plaintext_size"),
        ("Tamaño con padding (bytes)", "padded_size"),
        ("Tamaño texto cifrado (bytes)", "ciphertext_size"),
        ("Tamaño IV (bytes)", "iv_size"),
    ]

    for label, key in filas:
        print(f"║  {label:<30} ", end="")
        for r in resultados:
            print(f"│ {r[key]:>10} ", end="")
        print("║")

    # Tiempos con formato decimal
    print(f"║  {'Tiempo cifrado (ms, prom.)':<30} ", end="")
    for r in resultados:
        print(f"│ {r['tiempo_cifrado_ms']:>10.4f} ", end="")
    print("║")

    print(f"║  {'Tiempo descifrado (ms, prom.)':<30} ", end="")
    for r in resultados:
        print(f"│ {r['tiempo_descifrado_ms']:>10.4f} ", end="")
    print("║")

    print(f"║  {'Integridad verificada':<30} ", end="")
    for r in resultados:
        estado = "✅ Sí" if r["integridad"] else "❌ No"
        print(f"│ {estado:>10} ", end="")
    print("║")

    print("║                                                                  ║")
    print("╚════════════════════════════════════════════════════════════════════╝")


def mostrar_observaciones():
    """
    Muestra la sección de observaciones que el estudiante debe completar.
    """
    print("\n┌──────────────────────────────────────────────────────────────────┐")
    print("│  OBSERVACIONES (completa con tu análisis)                       │")
    print("├──────────────────────────────────────────────────────────────────┤")
    print("│                                                                  │")
    print("│  1. Mira la fila «Tamaño texto cifrado». ¿AES y DES miden lo     │")
    print("│     mismo con tu archivo? ¿Por qué? ¿Con qué tamaño de archivo   │")
    print("│     darían un resultado distinto?                                │")
    print("│     Respuesta: ________________________________________________ │")
    print("│                                                                  │")
    print("│  2. ¿Qué relación hay entre el tamaño de bloque y el padding?   │")
    print("│     Respuesta: ________________________________________________ │")
    print("│                                                                  │")
    print("│  3. ¿Por qué DES se considera inseguro hoy en día?              │")
    print("│     Respuesta: ________________________________________________ │")
    print("│                                                                  │")
    print("│  4. Una blockchain NO cifra sus bloques: usa hashes y firmas.   │")
    print("│     ¿Dónde sí tendría sentido AES en ese ecosistema? (pista:    │")
    print("│     ¿cómo protege una billetera la llave privada en disco?)     │")
    print("│     Respuesta: ________________________________________________ │")
    print("│                                                                  │")
    print("└──────────────────────────────────────────────────────────────────┘")


# ──────────────────────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ──────────────────────────────────────────────────────────────


def main():
    if len(sys.argv) < 2:
        print("╔══════════════════════════════════════════════════════════╗")
        print("║  Comparador de Algoritmos · BCY0010 · Trabajo Autónomo  ║")
        print("╠══════════════════════════════════════════════════════════╣")
        print("║  Uso:                                                   ║")
        print("║    python comparador_algoritmos.py <archivo.txt>        ║")
        print("╚══════════════════════════════════════════════════════════╝")
        sys.exit(1)

    archivo = sys.argv[1]

    if not os.path.exists(archivo):
        print(f"❌ Error: No se encontró '{archivo}'")
        sys.exit(1)

    # Leer archivo
    with open(archivo, "r", encoding="utf-8") as f:
        plaintext = f.read()

    if len(plaintext.encode("utf-8")) > TAMANIO_MAX:
        print(f"❌ Error: El archivo excede {TAMANIO_MAX} bytes")
        sys.exit(1)

    plaintext_bytes = plaintext.encode("utf-8")

    print(f"\n📊 Comparando algoritmos con '{archivo}' ({len(plaintext_bytes)} bytes)...")

    # Ejecutar cada algoritmo
    resultados = []
    for nombre in ALGORITMOS:
        print(f"  Probando {nombre}...")
        resultado = cifrar_con_algoritmo(plaintext_bytes, nombre)
        resultados.append(resultado)

    # Mostrar resultados
    mostrar_tabla_comparativa(resultados)
    mostrar_observaciones()

    print("\n💡 Tip: Captura esta pantalla como evidencia para tu entrega.\n")


if __name__ == "__main__":
    main()
