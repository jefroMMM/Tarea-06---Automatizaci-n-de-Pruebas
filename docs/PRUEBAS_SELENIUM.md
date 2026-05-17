# Pruebas automatizadas con Selenium y Python

Este documento describe como ejecutar las pruebas automatizadas del sistema de reservas academicas y que evidencias grabar para la entrega.

## Archivos agregados

- `requirements-selenium.txt`: dependencias de Python para Selenium y reporte HTML.
- `tests/selenium/test_reservas_selenium.py`: suite automatizada con `unittest`, Selenium WebDriver y Chrome.
- `reportes/`: carpeta generada automaticamente al ejecutar las pruebas con `pyunitreport`.

## Funcionalidades cubiertas

1. Inicio de sesion de administrador con redireccion al dashboard.
2. Navegacion hacia recuperacion de contrasena.
3. Carga del dashboard administrativo, tabla de zonas y modal de nueva zona.
4. Carga de la vista de estudiante, consulta de espacios y navegacion a mis reservas.
5. Validacion del modal de reserva cuando la hora inicial es mayor que la hora final.

## Requisitos

- Docker Desktop en ejecucion.
- Google Chrome instalado.
- Python 3.10 o superior.
- Dependencias instaladas con:

```bash
pip install -r requirements-selenium.txt
```

## Levantar el sistema

Desde la raiz del proyecto, iniciar backend y base de datos:

```bash
docker compose up --build
```

En otra terminal, servir las vistas HTML desde la raiz del proyecto:

```bash
python -m http.server 5500
```

Las pruebas asumen estas rutas por defecto:

- Frontend: `http://127.0.0.1:5500/`
- Backend: `http://localhost:3000/`

Si se usan otros puertos, se pueden cambiar con variables de entorno:

```bash
$env:PROJECT_BASE_URL="http://127.0.0.1:5500/"
$env:API_BASE_URL="http://localhost:3000/"
```

## Ejecutar pruebas

Flujo largo para grabar la primera demostracion solicitada:

```bash
python tests/selenium/flujo_01_admin_demo.py
```

Este flujo realiza acciones incorrectas y luego las corrige donde conviene para la demo: login con correo invalido, login correcto, revision del dashboard, gestion de zonas, creacion correcta de una zona tipo salon, cambio de estado de `Salon A-101`, y creacion de usuario primero sin rol y luego con rol estudiante.

Modo visible, recomendado para grabar el video:

```bash
python tests/selenium/test_reservas_selenium.py
```

Por defecto, el script espera 3 segundos entre acciones para que el video muestre claramente cada paso. El tiempo se puede cambiar con `DEMO_DELAY`:

```bash
$env:DEMO_DELAY="1"
python tests/selenium/test_reservas_selenium.py
```

Modo headless:

```bash
$env:HEADLESS="1"
python tests/selenium/test_reservas_selenium.py
```

Al finalizar se genera un reporte HTML en `reportes/`.

## Video de demostracion

Para la entrega, grabar la pantalla mostrando:

1. El backend levantado con `docker compose up --build`.
2. El servidor de vistas con `python -m http.server 5500`.
3. La ejecucion del comando `python tests/selenium/test_reservas_selenium.py`.
4. El navegador Chrome abriendose automaticamente y ejecutando los flujos.
5. El resultado final en terminal y el reporte HTML generado en `reportes/`.

Opciones simples para grabar:

- Windows: `Win + G` para abrir Xbox Game Bar y grabar pantalla.
- OBS Studio: crear una fuente de captura de pantalla y exportar en MP4.

Nombre sugerido del archivo:

```text
video_pruebas_selenium_reservas_academicas.mp4
```
