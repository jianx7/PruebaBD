# -----------------------------
# Imagen para la API (FastAPI)
# - usa Python oficial
# - copia requirements y los instala
# - copia la app y expone uvicorn
# -----------------------------
FROM python:3.11-slim

# Evitar buffers y mantener logs en tiempo real
ENV PYTHONUNBUFFERED=1

# Directorio de trabajo
WORKDIR /usr/src/app

# Copiar requirements (mejor cache)
COPY requirements.txt .

# Instalar dependencias del sistema (si necesitas libpq-dev, etc)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
  && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la app
COPY ./app ./app

# Puerto que usará uvicorn
EXPOSE 8000

# Comando por defecto (se sobreescribe en docker-compose para desarrollo)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
