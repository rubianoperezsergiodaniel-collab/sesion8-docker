import os
import time

import psycopg2
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Datos de conexión: vienen de las variables de entorno definidas en compose.yaml
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "registro"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin123"),
}


def obtener_conexion():
    return psycopg2.connect(**DB_CONFIG)


def inicializar_bd(reintentos=10):
    """Crea la tabla si no existe. Reintenta mientras PostgreSQL arranca."""
    for intento in range(1, reintentos + 1):
        try:
            with obtener_conexion() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS estudiantes (
                        id SERIAL PRIMARY KEY,
                        nombres VARCHAR(100) NOT NULL,
                        apellidos VARCHAR(100) NOT NULL,
                        documento VARCHAR(20) UNIQUE NOT NULL,
                        fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
            print("Base de datos lista.", flush=True)
            return
        except psycopg2.OperationalError:
            print(f"Esperando a PostgreSQL... intento {intento}", flush=True)
            time.sleep(2)
    raise RuntimeError("No fue posible conectarse a PostgreSQL")


@app.route("/")
def inicio():
    buscar = request.args.get("buscar", "").strip()
    with obtener_conexion() as conn, conn.cursor() as cur:
        if buscar:
            patron = f"%{buscar}%"
            cur.execute(
                """
                SELECT id, nombres, apellidos, documento, fecha_registro
                FROM estudiantes
                WHERE documento ILIKE %s OR nombres ILIKE %s OR apellidos ILIKE %s
                ORDER BY id
                """,
                (patron, patron, patron),
            )
        else:
            cur.execute(
                "SELECT id, nombres, apellidos, documento, fecha_registro "
                "FROM estudiantes ORDER BY id"
            )
        estudiantes = cur.fetchall()
    return render_template(
        "index.html",
        estudiantes=estudiantes,
        buscar=buscar,
        mensaje=request.args.get("mensaje"),
        error=request.args.get("error"),
    )


@app.route("/registrar", methods=["POST"])
def registrar():
    nombres = request.form.get("nombres", "").strip()
    apellidos = request.form.get("apellidos", "").strip()
    documento = request.form.get("documento", "").strip()

    if not (nombres and apellidos and documento):
        return redirect(url_for("inicio", error="Todos los campos son obligatorios."))

    try:
        with obtener_conexion() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO estudiantes (nombres, apellidos, documento) VALUES (%s, %s, %s)",
                (nombres, apellidos, documento),
            )
    except psycopg2.errors.UniqueViolation:
        return redirect(
            url_for("inicio", error=f"Ya existe un estudiante con documento {documento}.")
        )

    return redirect(url_for("inicio", mensaje="Estudiante registrado correctamente."))


if __name__ == "__main__":
    inicializar_bd()
    app.run(host="0.0.0.0", port=5000)
