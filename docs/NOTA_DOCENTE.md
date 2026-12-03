# Nota para el docente

Cómo están pensadas las pruebas y cómo validarlas con soluciones de referencia **sin
publicarlas**. Este repositorio es público y los estudiantes lo usan como base de sus forks:
ninguna solución de los `TODO` debe subirse.

## 1. Tres resultados posibles por prueba

| Resultado | Significado |
|---|---|
| `PASSED` | La función está implementada y se comporta como se pide. |
| `SKIPPED` con `pendiente: completa …` | La función todavía lanza `NotImplementedError` (no se completó el `TODO`). |
| `FAILED` | La función está implementada, pero hace algo incorrecto. |

En el repositorio plantilla deben salir **solo `PASSED` (material resuelto) y `SKIPPED`
(ejercicios)**. Un `FAILED` en la plantilla es un error del material.

Para revisar una entrega basta clonar el fork del estudiante y ejecutar:

```bash
uv run pytest            # o: python -m pytest
```

El resumen final (`-ra`) lista cada función pendiente con su archivo.

Para exigir que todo esté completo (por ejemplo, en una revisión final), el modo estricto
convierte los pendientes en fallas:

```bash
BCLAB_ESTRICTO=1 uv run pytest
```

## 2. Validar las pruebas con una implementación de referencia

Las pruebas importan los módulos a través de `tests/ayudantes.py::cargar()`. Si existe una
carpeta de soluciones, cada módulo que tenga un archivo con la **misma ruta relativa** se
carga desde ahí en lugar del archivo del repositorio:

```
soluciones/                        ← en la raíz del repo; ya está en .gitignore
├── encriptador.py
├── verificador_hash.py
└── laboratorios/
    ├── hash/ejercicio.py
    ├── merkle/ejercicio.py
    ├── firmas/ejercicio.py
    ├── cadena/ejercicio.py
    └── transacciones/ejercicio.py
```

También puede estar fuera del repositorio (recomendado, para no subirla por error):

```bash
BCLAB_SOLUCIONES=~/docencia/bcy0010-soluciones uv run pytest
```

Con soluciones activas:

- El encabezado de pytest dice `Soluciones de referencia: ACTIVAS (N archivos en …)`.
- Se activa el modo estricto: si falta un archivo de solución, la prueba de ese módulo falla
  en vez de saltarse, para que se note.
- Lo esperado es **todo `PASSED`**. Si algo falla con la solución de referencia, el error
  está en la prueba (o en la solución).

Para comprobar que las pruebas detectan errores, conviene tener además una copia con errores
típicos (IV fijo, llave de 16 bytes, leer solo el primer bloque del archivo, ignorar el lado
en la prueba de Merkle, no revisar el enlace entre bloques, etc.) y verificar que esas
pruebas fallen:

```bash
BCLAB_SOLUCIONES=~/docencia/bcy0010-soluciones-con-errores uv run pytest
```

Cómo escribir una solución: copia el archivo del ejercicio, completa los `TODO` y borra cada
`raise NotImplementedError`. Los ejercicios de `laboratorios/` importan desde su `ejemplo.py`
(por ejemplo `from laboratorios.merkle.ejemplo import …`); las soluciones pueden hacer lo
mismo.

### Validar también en GitHub Actions (opcional)

El CI incluido no usa soluciones (no hay ninguna publicada). Si se quiere validar en CI, una
opción es guardar las soluciones en un repositorio **privado** y, en un flujo de trabajo
aparte, clonarlo con un token guardado como *secret* y ejecutar
`BCLAB_SOLUCIONES=<ruta> uv run pytest`. Queda a criterio del docente; no está configurado.

## 3. CI en los forks y en los pull requests

El flujo `.github/workflows/ci.yml` ejecuta `ruff check`, `pytest` (Python 3.10, 3.12 y
3.13) y los notebooks. En el fork de un estudiante:

- Las funciones sin completar aparecen como `SKIPPED`: el CI queda en verde.
- Una implementación incorrecta hace fallar el CI.
- `ruff check` también puede fallar por estilo (por ejemplo, una importación sin usar).
  Se corrige con `uv run ruff check --fix .`.

## 4. Mantener el material

```bash
uv sync                                  # entorno
uv run ruff check . && uv run ruff format .
uv run pytest                            # plantilla: PASSED + SKIPPED, cero FAILED
uv run pytest --nbmake notebooks         # los notebooks se ejecutan sin errores
```

Los notebooks se guardan **sin salidas**. Si se editan en Jupyter o Colab, conviene limpiar
las salidas antes de hacer commit.

Las pruebas de L4 (`tests/test_l4_cadena.py`) usan nonces calculados de antemano para una
cadena fija. Si se cambia la forma de calcular el hash del bloque en
`laboratorios/cadena/ejemplo.py`, hay que recalcular la lista `NONCES`. Lo mismo ocurre con
las direcciones esperadas de L3 si se cambia el formato de dirección.
