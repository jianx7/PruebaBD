#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'   # evita problemas con espacios en nombres de archivo

# -----------------------------
# run_migrations.sh
# - Espera a que Postgres responda
# - Ejecuta todos los SQL que estén en los directorios /migrations y /seeds
# - Pensado para usarse como entrypoint "migrator" en docker-compose
# -----------------------------

# -----------------------------
# 0) Cargar .env si existe (forma robusta)
# -----------------------------
if [ -f .env ]; then
    # exporta variables definidas en .env que estén en formato KEY=VALUE (ignora comentarios)
    # No soporta líneas complejas con export, comillas multilínea, etc.
    set -o allexport
    # filtrar líneas vacías y comentarios
    grep -v '^\s*#' .env | grep -v '^\s*$' | sed 's/\r$//' | while IFS='=' read -r key val; do
    # eliminar comillas alrededor del valor si existen
    val="${val%\"}"
    val="${val#\"}"
    val="${val%\'}"
    val="${val#\'}"
    export "$key"="$val"
    done
    set +o allexport
fi

# -----------------------------
# 1) Variables por defecto
# -----------------------------
DB_HOST=${DB_HOST:-db}
DB_PORT=${POSTGRES_PORT:-5432}
DB_NAME=${POSTGRES_DB:-gitas_soft}
DB_USER=${POSTGRES_USER:-postgres}
DB_PASS=${POSTGRES_PASSWORD:-postgres}

# PGPASSWORD para psql no pedir contraseña
export PGPASSWORD="${DB_PASS}"

# -----------------------------
# 2) Esperar a que la base de datos esté lista
# -----------------------------
wait_for_db() {
    echo "Esperando a que la base de datos esté lista en ${DB_HOST}:${DB_PORT}..."
    until pg_isready -h "${DB_HOST}" -p "${DB_PORT}" -U "${DB_USER}" -d "${DB_NAME}" >/dev/null 2>&1; do
    sleep 1
    done
    echo "Base de datos lista."
}

# -----------------------------
# 3) Función que aplica .sql desde un directorio
# - usa find para evitar problemas con espacios y ordena por nombre
# -----------------------------
apply_sql_dir() {
    local dir="$1"
    if [ -d "$dir" ]; then
    echo "Aplicando SQL desde $dir ..."
    # find lista solo ficheros .sql y .sh (si tienes scripts bash), ordenados por nombre
    find "$dir" -maxdepth 1 -type f \( -iname '*.sql' -o -iname '*.sh' \) -print0 \
      | xargs -0 -n1 -I{} bash -c 'f="{}"; echo " -> Ejecutando $f"; case "$f" in *.sql) psql -h "'"${DB_HOST}"'" -p "'"${DB_PORT}"'" -U "'"${DB_USER}"'" -d "'"${DB_NAME}"'" -f "$f" ;; *.sh) bash "$f" ;; esac'
    else
    echo "Directorio $dir no existe, se omite."
    fi
}

# -----------------------------
# 4) Ejecutar
# -----------------------------
wait_for_db
apply_sql_dir /migrations
apply_sql_dir /seeds

echo "Migraciones y seeds aplicadas. Terminando migrator."
