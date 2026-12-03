"""Configuración común de pytest: muestra en el encabezado en qué modo se corre."""

from ayudantes import DIR_SOLUCIONES, ESTRICTO, SOLUCIONES_ACTIVAS


def pytest_report_header(config):
    if SOLUCIONES_ACTIVAS:
        n = sum(1 for _ in DIR_SOLUCIONES.rglob("*.py"))
        return [
            f"Soluciones de referencia: ACTIVAS ({n} archivos en {DIR_SOLUCIONES})",
            "Modo estricto: una función pendiente cuenta como falla.",
        ]
    lineas = ["Soluciones de referencia: no (se prueba el código del repositorio)."]
    if ESTRICTO:
        lineas.append("Modo estricto (BCLAB_ESTRICTO): una función pendiente cuenta como falla.")
    else:
        lineas.append("Las funciones con TODO aparecen como SKIPPED con el mensaje 'pendiente'.")
    return lineas
