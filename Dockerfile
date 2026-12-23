# JupyterLab con el entorno exacto del curso (uv.lock). Uso: docker compose up
FROM ghcr.io/astral-sh/uv:0.13.12-python3.13-trixie-slim

# El entorno vive en /opt/venv, fuera de la carpeta del curso: así no choca con un
# .venv creado en tu computador.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=0
WORKDIR /curso
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-cache --group docker

ENV PATH=/opt/venv/bin:$PATH HOME=/home/estudiante USER=estudiante UV_NO_SYNC=1 UV_FROZEN=1 \
    PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Usuario sin privilegios. La carpeta personal admite otros uid (ver ID_USUARIO en compose.yaml).
RUN useradd --create-home --uid 1000 estudiante && chmod 1777 /home/estudiante
COPY --chown=estudiante . .
USER estudiante

EXPOSE 8888
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --start-interval=2s \
    CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8888/api', timeout=4)"]

# Jupyter crea un token nuevo en cada arranque; no lo desactives.
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser"]
