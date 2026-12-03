"""
encriptador.py — Cifrado simétrico AES-256 con PyCryptodome
============================================================
BCY0010 · Fundamentos de Blockchain
EA1 · Act 1.1 · Encriptador simple y compraventa
IL1.1 · IL1.2

Descripción:
    Programa de línea de comandos que cifra y descifra archivos
    de texto plano (máximo 1 KB) utilizando AES-256 en modo CBC.

Uso:
    python encriptador.py cifrar <archivo.txt>
    python encriptador.py descifrar <archivo.enc>

Cómo trabajar los TODO:
    Cada función incompleta termina con una línea
    `raise NotImplementedError(...)`. Completa los TODO y luego BORRA
    esa línea. Mientras siga ahí, el programa te dirá qué falta y las
    pruebas (`pytest`) mostrarán la función como "pendiente".

Nota de seguridad:
    AES-CBC solo da CONFIDENCIALIDAD: no detecta si alguien modificó
    el texto cifrado. En sistemas reales se usa cifrado autenticado
    (por ejemplo AES-GCM). Revisa examples/ejemplo_aes_gcm.py.

Autor: <TU NOMBRE>
Fecha: <FECHA>
"""

# ──────────────────────────────────────────────────────────────
# IMPORTACIONES
# ──────────────────────────────────────────────────────────────
# Módulos estándar de Python
import os
import sys

# Módulos de PyCryptodome para cifrado simétrico
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# Constantes
TAMANIO_LLAVE = 32  # 32 bytes = 256 bits (AES-256)
TAMANIO_BLOQUE = AES.block_size  # 16 bytes
TAMANIO_MAX_ARCHIVO = 1024  # 1 KB máximo
ARCHIVO_LLAVE = "secret.key"


# ──────────────────────────────────────────────────────────────
# FUNCIONES
# ──────────────────────────────────────────────────────────────


def generar_llave():
    """
    Genera una llave AES-256 criptográficamente segura y la guarda
    en un archivo. Si el archivo ya existe, carga la llave existente.

    Returns:
        bytes: Llave AES de 32 bytes.

    Conceptos clave:
        - get_random_bytes() usa el CSPRNG del sistema operativo.
        - Nunca uses random.randint() para generar llaves criptográficas.
        - La llave debe tener exactamente 32 bytes para AES-256.
    """
    if os.path.exists(ARCHIVO_LLAVE):
        # TODO 1: Leer la llave desde el archivo ARCHIVO_LLAVE en modo binario ("rb")
        #         y retornarla. Imprime "Llave cargada desde 'secret.key'".
        #
        # Pista: with open(ARCHIVO_LLAVE, "rb") as f: ...
        raise NotImplementedError("generar_llave(): falta el TODO 1 (cargar la llave)")
    else:
        # TODO 2: Generar una llave nueva usando get_random_bytes(TAMANIO_LLAVE),
        #         guardarla en el archivo ARCHIVO_LLAVE en modo binario ("wb"),
        #         imprimir "Nueva llave generada y guardada" y retornarla.
        #
        # Pista: key = get_random_bytes(TAMANIO_LLAVE)
        raise NotImplementedError("generar_llave(): falta el TODO 2 (generar la llave)")


def cifrar_archivo(ruta_archivo, key):
    """
    Cifra un archivo de texto plano usando AES-256 en modo CBC.

    Args:
        ruta_archivo (str): Ruta al archivo de texto plano.
        key (bytes): Llave AES de 32 bytes.

    Returns:
        tuple: (iv, ciphertext)
            - iv (bytes): Vector de inicialización de 16 bytes.
            - ciphertext (bytes): Texto cifrado.

    Raises:
        ValueError: Si el archivo excede 1 KB.
        FileNotFoundError: Si el archivo no existe.

    Proceso:
        1. Leer el archivo de texto plano.
        2. Validar que no exceda 1 KB.
        3. Convertir el texto a bytes (UTF-8).
        4. Crear un cifrador AES en modo CBC (genera IV automáticamente).
        5. Aplicar padding al texto (múltiplo de 16 bytes).
        6. Cifrar el texto con padding.
        7. Retornar el IV y el texto cifrado (ciphertext).
    """
    # Paso 1: Leer el archivo
    # TODO 3: Abrir ruta_archivo en modo lectura ("r") con encoding="utf-8"
    #         y leer todo su contenido en la variable `plaintext`.
    plaintext = ""  # Reemplaza esto

    # Paso 2: Validar tamaño
    if len(plaintext.encode("utf-8")) > TAMANIO_MAX_ARCHIVO:
        raise ValueError(
            f"El archivo excede el tamaño máximo de {TAMANIO_MAX_ARCHIVO} bytes (1 KB)"
        )

    # Paso 3: Convertir a bytes
    plaintext_bytes = plaintext.encode("utf-8")

    # Paso 4: Crear el cifrador AES en modo CBC
    # TODO 4: Crear un objeto cipher usando AES.new(key, AES.MODE_CBC)
    #         El IV se genera automáticamente al no especificarlo.
    cipher = None  # Reemplaza esto

    # Paso 5: Aplicar padding
    # TODO 5: Usar pad(plaintext_bytes, TAMANIO_BLOQUE) para agregar relleno
    #         al texto plano. Guardar en la variable `padded_data`.
    padded_data = None  # Reemplaza esto

    # Paso 6: Cifrar
    # TODO 6: Usar cipher.encrypt(padded_data) para cifrar.
    #         Guardar en la variable `ciphertext`.
    ciphertext = None  # Reemplaza esto

    # Cuando completes los TODO 3 a 6, BORRA la línea siguiente.
    raise NotImplementedError("cifrar_archivo(): faltan los TODO 3 a 6")

    # Paso 7: Obtener el IV y retornar
    iv = cipher.iv

    # Información para el usuario
    print(f"  Texto original:   {len(plaintext)} caracteres ({len(plaintext_bytes)} bytes)")
    print(f"  Con padding:      {len(padded_data)} bytes")
    print(f"  IV ({len(iv)} bytes):     {iv.hex()}")
    print(f"  Texto cifrado:    {len(ciphertext)} bytes")
    print(f"  Cifrado (hex):    {ciphertext.hex()[:64]}...")

    return iv, ciphertext


def descifrar(iv, ciphertext, key):
    """
    Descifra un texto cifrado usando AES-256 en modo CBC.

    Args:
        iv (bytes): Vector de inicialización (16 bytes).
        ciphertext (bytes): Texto cifrado.
        key (bytes): Llave AES de 32 bytes (la misma usada para cifrar).

    Returns:
        str: Texto plano descifrado.

    Proceso:
        1. Crear un descifrador AES con la misma llave e IV.
        2. Descifrar el texto cifrado.
        3. Remover el padding.
        4. Convertir de bytes a string (UTF-8).
    """
    # TODO 7: Paso 1 — Crear descifrador usando AES.new(key, AES.MODE_CBC, iv=iv)
    cipher = None  # Reemplaza esto

    # TODO 8: Paso 2 — Descifrar usando cipher.decrypt(ciphertext)
    padded_plaintext = None  # Reemplaza esto

    # TODO 9: Paso 3 — Remover padding usando unpad(padded_plaintext, TAMANIO_BLOQUE)
    plaintext_bytes = None  # Reemplaza esto

    # TODO 10: Paso 4 — Decodificar de bytes a string con .decode("utf-8")
    plaintext = None  # Reemplaza esto

    # Cuando completes los TODO 7 a 10, BORRA la línea siguiente.
    raise NotImplementedError("descifrar(): faltan los TODO 7 a 10")

    print(f"  Texto descifrado: {len(plaintext)} caracteres")

    return plaintext


def guardar_cifrado(archivo_salida, iv, ciphertext):
    """
    Guarda el IV y el texto cifrado en un solo archivo binario.

    Formato del archivo: [IV (16 bytes)] + [texto cifrado (N bytes)]

    Args:
        archivo_salida (str): Ruta del archivo de salida.
        iv (bytes): Vector de inicialización.
        ciphertext (bytes): Texto cifrado.
    """
    with open(archivo_salida, "wb") as f:
        f.write(iv + ciphertext)
    print(f"  Archivo cifrado guardado en: '{archivo_salida}'")


def cargar_cifrado(archivo_cifrado):
    """
    Lee un archivo cifrado y separa el IV del texto cifrado.

    Args:
        archivo_cifrado (str): Ruta del archivo .enc

    Returns:
        tuple: (iv, ciphertext)
    """
    with open(archivo_cifrado, "rb") as f:
        data = f.read()

    iv = data[:TAMANIO_BLOQUE]  # Primeros 16 bytes = IV
    ciphertext = data[TAMANIO_BLOQUE:]  # El resto = texto cifrado

    print(f"  IV leído:         {iv.hex()}")
    print(f"  Texto cifrado:    {len(ciphertext)} bytes")

    return iv, ciphertext


def nombre_descifrado(archivo_cifrado):
    """'mensaje.txt.enc' -> 'mensaje.txt.dec.txt' (solo reemplaza la extensión final)."""
    base = archivo_cifrado[: -len(".enc")] if archivo_cifrado.endswith(".enc") else archivo_cifrado
    return base + ".dec.txt"


# ──────────────────────────────────────────────────────────────
# PROGRAMA PRINCIPAL
# ──────────────────────────────────────────────────────────────


def _salir_con_error(mensaje, detalle=None):
    print(f"❌ {mensaje}")
    if detalle:
        print(f"   {detalle}")
    sys.exit(1)


def main():
    """
    Punto de entrada del programa.

    Uso:
        python encriptador.py cifrar <archivo.txt>
        python encriptador.py descifrar <archivo.enc>
    """
    if len(sys.argv) < 3:
        print("╔══════════════════════════════════════════════════════════╗")
        print("║  Encriptador AES-256 · BCY0010 · Act 1.1                 ║")
        print("╠══════════════════════════════════════════════════════════╣")
        print("║  Uso:                                                    ║")
        print("║    python encriptador.py cifrar    <archivo.txt>         ║")
        print("║    python encriptador.py descifrar <archivo.enc>         ║")
        print("╚══════════════════════════════════════════════════════════╝")
        sys.exit(1)

    accion = sys.argv[1].lower()
    archivo = sys.argv[2]

    try:
        if accion == "cifrar":
            print(f"\n🔒 Cifrando '{archivo}'...")
            print("─" * 40)

            key = generar_llave()
            if key is None:
                _salir_con_error("generar_llave() retornó None.", "Revisa que retorne la llave.")

            try:
                iv, ciphertext = cifrar_archivo(archivo, key)
            except (ValueError, OSError) as e:
                _salir_con_error(f"Error al cifrar: {e}")

            guardar_cifrado(archivo + ".enc", iv, ciphertext)
            print("─" * 40)
            print("✅ Cifrado completado exitosamente.\n")

        elif accion == "descifrar":
            print(f"\n🔓 Descifrando '{archivo}'...")
            print("─" * 40)

            if not os.path.exists(ARCHIVO_LLAVE):
                _salir_con_error(
                    f"No se encontró el archivo de llave '{ARCHIVO_LLAVE}'.",
                    "Necesitas la misma llave usada para cifrar.",
                )

            key = generar_llave()
            iv, ciphertext = cargar_cifrado(archivo)

            try:
                texto = descifrar(iv, ciphertext, key)
            except ValueError as e:
                _salir_con_error(
                    f"Error al descifrar: {e}",
                    "¿Usaste la misma llave? ¿El archivo .enc fue modificado?",
                )

            if texto is None:
                _salir_con_error("descifrar() retornó None.", "Revisa que retorne el texto.")

            archivo_salida = nombre_descifrado(archivo)
            with open(archivo_salida, "w", encoding="utf-8") as f:
                f.write(texto)
            print(f"  Archivo descifrado guardado en: '{archivo_salida}'")
            print("─" * 40)
            print("✅ Descifrado completado exitosamente.\n")

        else:
            _salir_con_error(f"Acción '{accion}' no reconocida.", "Usa 'cifrar' o 'descifrar'.")

    except NotImplementedError as e:
        _salir_con_error(f"Pendiente: {e}", "Completa los TODO y borra la línea `raise`.")


if __name__ == "__main__":
    main()
