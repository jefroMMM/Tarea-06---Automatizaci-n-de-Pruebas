# Sistema de Reservas Academicas

Sistema para gestionar reservas de espacios academicos como salones, laboratorios y auditorios.

## Requisitos

- Docker Desktop instalado y en ejecucion.
- Python 3 instalado.
- Google Chrome instalado.
- Puerto `3000` disponible para el backend.
- Puerto `5432` disponible para PostgreSQL.
- Puerto `5500` disponible para servir las vistas HTML.

## Variables de entorno

El proyecto usa un archivo `.env`. Puedes tomar como base el archivo `.env.example`.

```env
DB_PASSWORD=tu_password_bd
PORT=3000
DATABASE_URL=postgresql://admin:tu_password_bd@db:5432/reservas_db
EMAIL_USER=tu_correo@gmail.com
EMAIL_PASS=tu_contrasena_de_aplicacion
```

Notas:

- `.env` no debe subirse al repositorio porque contiene credenciales.
- `DB_PASSWORD` se usa para crear la base de datos en Docker.
- `DATABASE_URL` debe apuntar al servicio `db` porque el backend corre dentro de Docker.
- `EMAIL_USER` y `EMAIL_PASS` se usan para enviar credenciales temporales por correo al crear usuarios.

## Como ejecutar el programa

1. Abre una terminal en la raiz del proyecto.
2. Verifica que exista el archivo `.env`.
3. Levanta la base de datos y el backend:

```powershell
docker compose up --build
```

4. En otra terminal, desde la raiz del proyecto, levanta el servidor para las vistas HTML:

```powershell
python -m http.server 5500
```

5. Abre el login en el navegador:

```text
http://127.0.0.1:5500/VistasUniversales/LoginGeneral.html
```

Vista principales:

- Login: `http://127.0.0.1:5500/VistasUniversales/LoginGeneral.html`

## Credenciales de prueba

Profesor/Admin:

```text
Correo: admin@institucion.edu
Contrasena: admin
```

Estudiante:

```text
Correo: Estudiante@prueba.com
Contrasena: Estudiante
```

## Pruebas automatizadas con Selenium

Las pruebas se encuentran en:

```text
tests/selenium/
```

Flujos disponibles:

- `ProfesorPruebas.py`: flujo de profesor/admin.
- `Estudiante.py`: flujo de estudiante.

## Instalar dependencias de pruebas

Desde la raiz del proyecto:

```powershell
pip install -r requirements-selenium.txt
```

## Levantar el entorno para pruebas

Antes de correr Selenium deben estar activos:

1. Backend y base de datos:

```powershell
docker compose up --build
```

2. Servidor de vistas HTML:

```powershell
python -m http.server 5500
```

## Ejecutar pruebas Selenium

Desde la raiz del proyecto:

```powershell
python tests/selenium/ProfesorPruebas.py
```

```powershell
python tests/selenium/Estudiante.py
```

Si ya estas dentro de `tests/selenium`, ejecuta:

```powershell
python ProfesorPruebas.py
```

```powershell
python Estudiante.py
```

Al finalizar, cada flujo genera un reporte HTML en la carpeta `reportes/`:

```text
reportes/profesor-report.html
reportes/estudiante-report.html
```

Cada accion importante del flujo aparece como una prueba separada en el reporte. Por ejemplo: login, dashboard, gestion de zonas, crear zona, gestion de usuarios, crear reserva, validar conflicto y eliminar reserva.

## Velocidad de la demostracion

Los scripts usan pausas para que el flujo se pueda ver bien en video. Puedes cambiar la duracion con `DEMO_DELAY`.

Ejemplo:

```powershell
$env:DEMO_DELAY="5"
python tests/selenium/Estudiante.py
```

## Errores comunes

- Si Chrome muestra advertencia de `chromedriver`, elimina el `chromedriver.exe` viejo del PATH o instala una version compatible con tu Chrome.
- Si Selenium no encuentra espacios activos, activa un espacio desde gestion de zonas o reinicia la base de datos con los datos iniciales.
- Si falla el envio de correo al crear usuarios, revisa `EMAIL_USER` y `EMAIL_PASS` en `.env`.
- Si el comando `python tests/selenium/Estudiante.py` falla por ruta duplicada, revisa desde que carpeta estas ejecutando el comando.

## Endpoints principales

- `POST /api/login`
- `POST /api/usuarios`
- `GET /api/usuarios`
- `GET /api/espacios`
- `POST /api/espacios`
- `PUT /api/espacios/:id`
- `DELETE /api/espacios/:id`
- `GET /api/reservas/usuario/:id_usuario`
- `GET /api/reservas/espacio/:id_espacio/fecha/:fecha`
- `POST /api/reservas`
- `PUT /api/reservas/:id/cancelar`
- `GET /api/estadisticas`

## Base de datos

La base de datos se inicializa automaticamente la primera vez que se crea el contenedor de PostgreSQL usando:

```text
sql/esquema.sql
```

Si necesitas reconstruir la base desde cero, elimina el contenedor y el volumen de PostgreSQL y luego ejecuta de nuevo:

```powershell
docker compose up --build
```

## Documentacion de analisis

La documentacion de analisis se encuentra en:

```text
docs/ANALISIS.md
```
