# Sesión 8 – Práctica Docker y Docker Compose

Guía paso a paso para ejecutar las dos actividades en **Windows (CMD)** y tomar las capturas de evidencia.

## Requisitos previos

1. Tener instalado **Docker Desktop** y que esté **abierto y en ejecución** (ícono de la ballena en la barra de tareas, en verde/"Engine running").
2. Comprobar en CMD:

```bash
docker --version
```

```bash
docker compose version
```

> Si el puerto 5000 está ocupado, cierre la actividad anterior con `docker compose down` antes de iniciar la siguiente (ambas usan el puerto 5000).

---

## Estructura del proyecto

```
desktop-tutorial/
├── actividad_1_docker/
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── compose.yaml
├── actividad_2_registro_estudiantes/
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── compose.yaml
│   └── templates/
│       └── index.html
└── GUIA_EJECUCION.md
```

Puede copiar las carpetas a `D:\` (como pide la guía) o trabajar desde donde las descargó.

---

## ACTIVIDAD 1 – Aplicación web con Docker y Docker Compose

### Paso 1. Ir a la carpeta del proyecto

```bash
D:
```

```bash
cd actividad_1_docker
```

### 📸 Evidencia 1 – Estructura de archivos

```bash
dir
```

Capture la ventana mostrando `app.py`, `requirements.txt`, `Dockerfile` y `compose.yaml`.
(Opcional: `type app.py`, `type Dockerfile`, `type compose.yaml` para mostrar el contenido.)

### 📸 Evidencia 2 – Construcción de la imagen

```bash
docker build -t empresa_web .
```

Capture cuando termine (debe verse `naming to docker.io/library/empresa_web` / `FINISHED`). Puede confirmar con:

```bash
docker images
```

### Paso 7. Ejecutar la aplicación

```bash
docker compose up -d --build
```

### 📸 Evidencia 3 – Contenedor en ejecución

```bash
docker compose ps
```

Debe aparecer `empresa_web` con estado **Up** y puertos `0.0.0.0:5000->5000/tcp`.

### 📸 Evidencia 4 – Resultado en el navegador

Abra <http://localhost:5000>. Debe verse:

> Bienvenidos a mi primera aplicación empresarial.

Capture el navegador mostrando la URL y el mensaje.

### 📸 Evidencia 5 – Detención de los servicios

```bash
docker compose down
```

Capture la salida (`Container empresa_web Removed`, `Network ... Removed`). Puede ejecutar `docker compose ps` de nuevo para mostrar que ya no hay contenedores.

---

## ACTIVIDAD 2 – Sistema de registro de estudiantes (Flask + PostgreSQL)

### Paso 1. Ir a la carpeta

```bash
cd ..\actividad_2_registro_estudiantes
```

### 📸 Evidencia 1 – Archivos del proyecto

```bash
dir
```

```bash
type compose.yaml
```

Muestre que existen `app.py`, `requirements.txt`, `Dockerfile`, `compose.yaml` y la carpeta `templates`.

### Paso 2. Levantar los servicios

```bash
docker compose up -d --build
```

La primera vez descarga la imagen `postgres:16` y construye la de la aplicación (puede tardar unos minutos).

### 📸 Evidencia 2 – Contenedores ejecutándose

```bash
docker compose ps
```

Deben aparecer **dos** contenedores:

| Contenedor | Servicio | Estado |
|---|---|---|
| `registro_db` | PostgreSQL | Up (healthy) |
| `registro_web` | Flask | Up – `0.0.0.0:5000->5000/tcp` |

Evidencia adicional de la **red** y el **volumen**:

```bash
docker network ls
```

```bash
docker volume ls
```

(Se verán `actividad_2_registro_estudiantes_red_registro` y `actividad_2_registro_estudiantes_datos_postgres`.)

### 📸 Evidencia 3 – Aplicación web funcionando

Abra <http://localhost:5000> y capture la página "Sistema de Registro de Estudiantes".

### 📸 Evidencia 4 – Registro y consulta de estudiantes

1. Registre 2 o 3 estudiantes (nombres, apellidos, documento) → aparece el mensaje verde *"Estudiante registrado correctamente."* y el estudiante en la tabla.
2. Escriba un documento en **Consultar estudiantes** y pulse **Buscar** → se filtra la tabla.
3. (Opcional) Intente registrar un documento repetido → aparece un mensaje de error, porque el documento es único.

Consulta directa a la base de datos (evidencia de que los datos están en PostgreSQL):

```bash
docker exec -it registro_db psql -U admin -d registro -c "SELECT * FROM estudiantes;"
```

### 📸 Evidencia extra – Persistencia con el volumen

```bash
docker compose down
```

```bash
docker compose up -d
```

Recargue <http://localhost:5000>: los estudiantes **siguen ahí**, porque los datos se guardan en el volumen `datos_postgres`.

### Detener

```bash
docker compose down
```

> `docker compose down -v` además **borra el volumen** (se pierden los datos). Úselo solo si quiere empezar de cero.

---

## Breve explicación del funcionamiento de Docker Compose

**Docker Compose** es una herramienta que permite definir y ejecutar aplicaciones formadas por **varios contenedores** mediante un único archivo YAML (`compose.yaml`). En lugar de ejecutar varios `docker run` con muchas opciones, se describen los servicios, redes y volúmenes, y con un solo comando (`docker compose up`) se crean y arrancan todos.

En la Actividad 2 el archivo `compose.yaml` define:

- **Servicio `db`**: usa la imagen oficial `postgres:16`, crea la base `registro` con usuario y contraseña mediante variables de entorno, y tiene un *healthcheck* (`pg_isready`) para saber cuándo está lista.
- **Servicio `web`**: se construye a partir del `Dockerfile` (Python 3.12 + Flask + psycopg2), publica el puerto `5000` y recibe los datos de conexión por variables de entorno.
- **`depends_on` con `condition: service_healthy`**: la aplicación solo arranca cuando PostgreSQL está listo.
- **Red `red_registro` (bridge)**: ambos contenedores se comunican por nombre de servicio; por eso la app se conecta al host `db` y no a una IP.
- **Volumen `datos_postgres`**: guarda `/var/lib/postgresql/data` fuera del contenedor, de modo que la información persiste aunque se eliminen los contenedores.

Comandos principales: `docker compose up -d --build` (construir y levantar), `docker compose ps` (ver estado), `docker compose logs` (ver registros), `docker compose down` (detener y eliminar contenedores y red).

---

## Comparación de las dos actividades

| Aspecto | Actividad 1 | Actividad 2 |
|---|---|---|
| Objetivo | Mostrar un mensaje de bienvenida | Registrar y consultar estudiantes |
| Número de servicios | 1 (`web`) | 2 (`web` + `db`) |
| Tecnologías | Python + Flask | Python + Flask + PostgreSQL |
| Dependencias | `flask` | `flask`, `psycopg2-binary` |
| Imágenes | Una propia (Dockerfile) | Una propia + imagen oficial `postgres:16` |
| Base de datos | No usa | PostgreSQL |
| Persistencia de datos | No (no guarda información) | Sí, mediante el volumen `datos_postgres` |
| Red | Red por defecto creada por Compose | Red personalizada `red_registro` (bridge) |
| Variables de entorno | No | Sí (credenciales y conexión a la BD) |
| Orden de arranque | No aplica | `depends_on` + `healthcheck` |
| Interfaz | Texto plano | Formulario HTML + tabla de consulta |
| Complejidad | Básica: introduce Dockerfile y Compose | Intermedia: aplicación multicontenedor real |

**Conclusión:** la Actividad 1 muestra el flujo básico de Docker (código → Dockerfile → imagen → contenedor) y cómo Compose simplifica su ejecución. La Actividad 2 demuestra la verdadera ventaja de Docker Compose: orquestar varios servicios independientes que se comunican por una red interna, conservan su información con volúmenes y se administran con un solo archivo y un solo comando.
