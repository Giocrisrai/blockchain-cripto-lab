# Blockchain Cripto Lab · BCY0010

> **English summary.** Hands-on cryptography lab for the *Blockchain Fundamentals* course
> (BCY0010) at Duoc UC, School of Informatics and Telecommunications. Activity 1.1 builds an
> AES-256 file encryptor and a SHA-256 integrity checker; five follow-up labs cover hash
> properties and the avalanche effect, Merkle trees and inclusion proofs, Ed25519 digital
> signatures and addresses, a minimal proof-of-work blockchain, and signed transactions. Each
> lab has a solved example, an exercise with `TODO`s, automated tests (pending exercises show
> up as *skipped*, wrong ones *fail*), and a notebook that runs in Google Colab. Python 3.11.5+,
> PyCryptodome only. Course material is licensed CC BY-NC-SA 4.0; code is MIT. The rest of
> this document is in Spanish.
>
> **[Watch the explainer video](https://giocrisrai.github.io/blockchain-cripto-lab/)** (under 2
> minutes, in English, no sound): hashes, Merkle trees, signatures and a tampered chain, computed
> with the code in this repository.

[![CI](https://github.com/Giocrisrai/blockchain-cripto-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/Giocrisrai/blockchain-cripto-lab/actions/workflows/ci.yml)

| Campo | Detalle |
|-------|---------|
| Asignatura | **BCY0010 - Fundamentos de Blockchain** |
| Experiencia | EA1 - Herramientas criptográficas y sistemas distribuidos |
| Indicadores (Actividad 1.1) | IL1.1 (fundamentos históricos) - IL1.2 (criptografía aplicada) |
| Duración (Actividad 1.1) | 3 horas pedagógicas (Semana 1) |
| Escuela | Informática y Telecomunicaciones - Duoc UC |
| Autor | Giocrisrai Godoy Bonillo |

---

## Mapa de actividades

| # | Actividad | Qué se aprende | Notebook | Ejercicio | Pruebas |
|---|---|---|---|---|---|
| 1.1 | **Encriptador simple** (evaluada) | Cifrado simétrico AES-256-CBC, IV, padding, SHA-256, AES vs DES | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/blockchain-cripto-lab/blob/main/notebooks/00_actividad_1_1.ipynb) | `encriptador.py`, `verificador_hash.py` | `tests/test_encriptador.py`, `tests/test_hash.py` |
| L1 | Propiedades del hash | Determinismo, efecto avalancha, colisiones y paradoja del cumpleaños | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/blockchain-cripto-lab/blob/main/notebooks/01_hash_avalancha.ipynb) | `laboratorios/hash/ejercicio.py` | `tests/test_l1_hash.py` |
| L2 | Árbol de Merkle | Raíz de Merkle, prueba de inclusión, nodos livianos | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/blockchain-cripto-lab/blob/main/notebooks/02_merkle.ipynb) | `laboratorios/merkle/ejercicio.py` | `tests/test_l2_merkle.py` |
| L3 | Firmas digitales | Llaves pública/privada (Ed25519), firma y verificación, direcciones con código de control | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/blockchain-cripto-lab/blob/main/notebooks/03_firmas.ipynb) | `laboratorios/firmas/ejercicio.py` | `tests/test_l3_firmas.py` |
| L4 | Cadena mínima | Enlace por hash, prueba de trabajo, validación y detección de manipulación | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/blockchain-cripto-lab/blob/main/notebooks/04_cadena_pow.ipynb) | `laboratorios/cadena/ejercicio.py` | `tests/test_l4_cadena.py` |
| L5 | Transacciones (opcional) | Transacciones firmadas, nonce contra repetición, doble gasto | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/blockchain-cripto-lab/blob/main/notebooks/05_transacciones.ipynb) | `laboratorios/transacciones/ejercicio.py` | `tests/test_l5_transacciones.py` |

Los laboratorios L1 a L5 son material complementario y progresivo: cada uno usa lo anterior.
Cada uno tiene un **ejemplo resuelto** (`ejemplo.py`), un **ejercicio** con `TODO`
(`ejercicio.py`) y sus **pruebas**. La teoría de todos está en
[`docs/CONCEPTOS.md`](docs/CONCEPTOS.md).

---

## Cómo trabajar

### Opción A: Google Colab (sin instalar nada)

1. Haz clic en el botón **Abrir en Colab** de la actividad.
2. Ejecuta la primera celda: clona este repositorio en Colab e instala las dependencias.
3. Para completar un ejercicio, abre el panel **Archivos** (ícono de carpeta), entra a
   `blockchain-cripto-lab/` y haz doble clic en el archivo: se abre un editor. Guarda con
   Ctrl+S (Cmd+S en Mac).
4. Los archivos de Colab **se borran al cerrar la sesión**. Descarga tus archivos (clic derecho
   → Descargar) o súbelos a tu fork antes de salir.

Si trabajas sobre tu fork, cambia `REPO_URL` en la primera celda por la URL de tu repositorio.

### Opción B: en tu computador

Requisitos: **Python 3.11.5 o superior**, **Git** y un editor (se recomienda **Visual Studio
Code**).

```bash
# 1. Haz un fork en GitHub y clónalo
git clone https://github.com/<tu-usuario>/blockchain-cripto-lab.git
cd blockchain-cripto-lab
```

**Con [uv](https://docs.astral.sh/uv/) (recomendado):**

```bash
uv sync                      # crea .venv e instala todo (incluye pytest y ruff)
uv run python encriptador.py cifrar examples/mensaje_prueba.txt
uv run pytest
```

**Con pip:**

```bash
python -m venv .venv
# Windows:          .venv\Scripts\activate
# macOS / Linux:    source .venv/bin/activate
pip install -r requirements.txt
python -c "from Crypto.Cipher import AES; print('PyCryptodome instalado correctamente')"
```

### Opción C: con Docker

Solo necesitas [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows, macOS
o Linux) y esta carpeta en tu computador. No hay que instalar Python.

```bash
docker compose up --build
```

Abre en el navegador el enlace que empieza con `http://127.0.0.1:8888/lab?token=` que aparece en
la terminal. Lo que guardes queda en tu carpeta. Para terminar, Ctrl+C. Para ejecutar las
pruebas u otro comando del curso:

```bash
docker compose run --rm curso pytest
```

Si el puerto 8888 está ocupado, define `PUERTO=8889` antes del comando (en PowerShell,
`$env:PUERTO=8889`) y cambia también el número en el enlace. JupyterLab solo acepta conexiones de tu computador y pide
el token: no lo desactives.

En los comandos de este documento, si usas uv antepón `uv run` (por ejemplo,
`uv run python encriptador.py …`).

---

## Actividad 1.1: Encriptador simple

Construirás un programa de cifrado simétrico en Python con **PyCryptodome**. Los archivos
principales tienen secciones `# TODO:` que debes completar durante la sesión.

Al completar esta actividad serás capaz de:

- Generar llaves criptográficas seguras (AES-256).
- Cifrar y descifrar archivos de texto plano.
- Verificar la integridad de archivos mediante funciones hash (SHA-256).
- Comparar algoritmos criptográficos (AES-256 vs DES).

**Cómo se marcan los TODO.** Cada función incompleta termina con una línea
`raise NotImplementedError(...)`. Completa los `TODO` y **borra esa línea**. Mientras siga ahí,
el programa te dirá qué falta y las pruebas mostrarán la función como `pendiente`.

### Parte 1: Completar `encriptador.py` (en clase)

1. **`generar_llave()`** - Generar y cargar una llave AES-256 (TODO 1 y 2).
2. **`cifrar_archivo()`** - Cifrar un archivo de texto con AES-256-CBC (TODO 3 a 6).
3. **`descifrar()`** - Descifrar un texto cifrado (TODO 7 a 10).
4. **`main()`** - Ya está implementado, no necesitas modificarlo.

Consulta `examples/ejemplo_aes.py` si necesitas ayuda.

```bash
# Cifrar
python encriptador.py cifrar examples/mensaje_prueba.txt

# Descifrar
python encriptador.py descifrar examples/mensaje_prueba.txt.enc
```

### Parte 2: Completar `verificador_hash.py` (en clase)

Implementa la función `calcular_hash()`, que calcula el SHA-256 de un archivo. Consulta
`examples/ejemplo_hash.py` si necesitas ayuda.

```bash
python verificador_hash.py examples/mensaje_prueba.txt examples/mensaje_prueba.txt.dec.txt
```

Si tu cifrado y descifrado funcionan correctamente, los hashes deben coincidir.

### Parte 3: Ejecutar `comparador_algoritmos.py` (trabajo autónomo)

Este script **ya está funcional**. Ejecútalo, analiza la tabla comparativa que genera y
responde las preguntas de observación que aparecen en pantalla.

```bash
python comparador_algoritmos.py examples/mensaje_prueba.txt
```

### Lectura complementaria: cifrado autenticado

AES-CBC no detecta si alguien modificó el texto cifrado. `examples/ejemplo_aes.py` lo
demuestra y `examples/ejemplo_aes_gcm.py` muestra la alternativa recomendada, **AES-GCM**.
No es parte de la evaluación; ver [`docs/CONCEPTOS.md`](docs/CONCEPTOS.md).

### Entregables

Para la evaluación formativa debes entregar:

1. **Enlace a tu repositorio GitHub** con el código completo (TODOs resueltos).
2. **Captura de pantalla** del programa cifrando y descifrando exitosamente.
3. **Verificación de integridad**: captura mostrando que el hash original coincide con el hash
   del archivo descifrado.
4. **Tabla comparativa AES-256 vs DES** generada por `comparador_algoritmos.py`, con tus
   observaciones respondidas.

### Orden sugerido de trabajo

| Paso | Archivo | Qué hacer |
|------|---------|-----------|
| 1 | `examples/ejemplo_aes.py` | Leer y ejecutar para entender AES-256 |
| 2 | `encriptador.py` | Completar los TODO |
| 3 | Probar cifrado/descifrado | `python encriptador.py cifrar examples/mensaje_prueba.txt` |
| 4 | `examples/ejemplo_hash.py` | Leer y ejecutar para entender SHA-256 |
| 5 | `verificador_hash.py` | Completar los TODO |
| 6 | Verificar integridad | `python verificador_hash.py examples/mensaje_prueba.txt examples/mensaje_prueba.txt.dec.txt` |
| 7 | Ejecutar pruebas | `python -m pytest tests/test_encriptador.py tests/test_hash.py` |
| 8 | Comparador (autónomo) | `python comparador_algoritmos.py examples/mensaje_prueba.txt` |

---

## Validar tu trabajo con pruebas

```bash
python -m pytest                                  # todas las pruebas
python -m pytest tests/test_encriptador.py        # solo una actividad
```

| Resultado | Significado |
|---|---|
| `PASSED` | La función hace lo que se pide. |
| `SKIPPED` · `pendiente: completa …` | Todavía hay `TODO` sin completar en esa función. |
| `FAILED` | La función está implementada, pero hace algo incorrecto: lee el mensaje. |

Al final aparece un resumen con cada función pendiente y su archivo. Las pruebas trabajan en
carpetas temporales: no tocan tu `secret.key` ni tus archivos `.enc`.

El repositorio tiene integración continua (GitHub Actions): en tu fork, cada `push` ejecuta
`ruff` (estilo), las pruebas y los notebooks.

---

## Estructura del proyecto

```
blockchain-cripto-lab/
├── README.md
├── LICENSE                      # CC BY-NC-SA 4.0 (material docente)
├── LICENSE-CODE                 # MIT (código)
├── pyproject.toml · uv.lock     # entorno con uv
├── requirements.txt             # para pip / Colab
│
├── encriptador.py               # Act. 1.1 — COMPLETAR los TODO
├── verificador_hash.py          # Act. 1.1 — COMPLETAR los TODO
├── comparador_algoritmos.py     # Act. 1.1 — YA FUNCIONAL (trabajo autónomo)
├── examples/
│   ├── ejemplo_aes.py           # AES-256-CBC resuelto + maleabilidad de CBC
│   ├── ejemplo_aes_gcm.py       # AES-256-GCM (cifrado autenticado)
│   ├── ejemplo_hash.py          # SHA-256 resuelto
│   └── mensaje_prueba.txt
│
├── laboratorios/
│   ├── hash/                    # L1 · ejemplo.py (resuelto) + ejercicio.py (TODO)
│   ├── merkle/                  # L2
│   ├── firmas/                  # L3
│   ├── cadena/                  # L4
│   └── transacciones/           # L5 (opcional)
│
├── notebooks/                   # guías ejecutables en Colab (00 a 05)
├── tests/                       # pruebas de cada actividad y del material resuelto
├── docs/
│   ├── CONCEPTOS.md             # teoría y fuentes
│   └── NOTA_DOCENTE.md          # cómo validar las pruebas con soluciones de referencia
├── video/                       # genera el video explicativo (en inglés)
└── .github/workflows/           # ruff + pytest + notebooks · video
```

---

## Bibliografía

- Arboledas Brihuega, D. (2017). *Criptografía sin secretos con Python*. RA-MA Editorial.
- Nakamoto, S. (2008). *Bitcoin: A Peer-to-Peer Electronic Cash System*. https://bitcoin.org/bitcoin.pdf
- [PyCryptodome Documentation](https://pycryptodome.readthedocs.io/)
- [Python hashlib](https://docs.python.org/3/library/hashlib.html)

Las fuentes de cada concepto (estándares NIST, RFC y artículos) están en
[`docs/CONCEPTOS.md`](docs/CONCEPTOS.md#fuentes).

---

## Licencia

© Giocrisrai Godoy Bonillo.

- **Material docente** (textos, guías, enunciados, documentación y las celdas de texto de los
  notebooks): [Creative Commons Atribución-NoComercial-CompartirIgual 4.0 Internacional
  (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es). Texto legal en
  [`LICENSE`](LICENSE).
- **Código fuente** (archivos `.py` y celdas de código de los notebooks): licencia MIT, en
  [`LICENSE-CODE`](LICENSE-CODE).

---

**Escuela de Informática y Telecomunicaciones - Duoc UC**
BCY0010 - Fundamentos de Blockchain
