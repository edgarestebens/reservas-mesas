# Proyecto final · Reservas de mesas

API didáctica para registrar mesas de restaurante y reservarlas. Usa FastAPI, Pydantic y MongoDB Atlas. Las rutas de este corte están abiertas: la seguridad (JWT, `/token`, `/me` y roles) queda pendiente.

Operaciones disponibles:

- **GET `/mesas`** — listar mesas
- **GET `/mesas/{numero}`** — buscar una mesa
- **POST `/mesas`** — crear una mesa
- **PUT `/mesas/{numero}`** — actualizar el nombre y la capacidad
- **DELETE `/mesas/{numero}`** — eliminar una mesa sin reservas
- **GET `/reservas`** — listar reservas
- **GET `/reservas/{id}`** — buscar una reserva
- **POST `/reservas`** — crear una reserva
- **PUT `/reservas/{id}`** — reemplazar los campos editables
- **DELETE `/reservas/{id}`** — eliminar una reserva

No hay frontend.

## De qué trata

La recepción del restaurante necesita un catálogo de mesas y un registro de reservas. La mesa se identifica por su `numero`, tiene un `nombre` visible, `capacidad` entre 1 y 20 y `fecha_creada` asignada por el servidor (UTC).

La reserva usa:

- `numero_mesa`
- `cliente` (dato ficticio)
- `comensales`
- `inicio` y `fin` con zona horaria

Reglas:

- el número de mesa es único
- la reserva exige que la mesa exista
- los comensales no superan la capacidad de esa mesa
- `inicio` debe ser anterior a `fin`
- dos reservas de la misma mesa no se cruzan; si una termina cuando empieza la otra, se aceptan
- no se elimina una mesa que aún tiene reservas
- no se reduce la capacidad por debajo de los comensales de una reserva existente

Códigos:

- `201` al crear
- `200` al consultar o actualizar
- `204` al eliminar
- `404` si la mesa o la reserva no existe
- `409` si el número de mesa se repite, si el intervalo se cruza o si intentas borrar una mesa con reservas
- `422` si la entrada no cumple el esquema o una regla de capacidad

Si una operación se rechaza, el estado guardado se conserva.

## Arquitectura

| Archivo | Responsabilidad |
| --- | --- |
| `app/main.py` | Punto de entrada de Uvicorn |
| `app/factory.py` | Ensambla la aplicación, abre y cierra MongoDB |
| `app/routes.py` | Contrato HTTP y traducción de errores |
| `app/dependencies.py` | Obtiene el servicio de la aplicación actual |
| `app/schemas.py` | Validar campos de entrada y salida |
| `app/service.py` | Comprobar reglas y registrar eventos |
| `app/repository.py` | Consultar y escribir mesas y reservas |
| `app/logging_config.py` | Formato JSON de eventos |
| `app/config.py` | Leer configuración desde `.env` |

La seguridad no está en este corte: no hay `app/auth.py`, ni rutas `/token` o `/me`.

## Requisitos

- Python 3.10 o posterior
- Una URI de MongoDB Atlas en un archivo `.env` local para ejecutar la API real
- Las pruebas no necesitan Atlas ni `.env`

## Instalación

Desde esta carpeta (la que contiene `requirements.txt` y `app/`):

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Si PowerShell bloquea la activación:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## Configuración de MongoDB

Copia `.env.example` como `.env` y completa `MONGODB_URI`. Conserva los nombres `MONGODB_USERNAME`, `MONGODB_PASSWORD` y `MONGODB_URI`.

Por defecto:

| Variable | Valor | Qué es |
| --- | --- | --- |
| `MONGODB_DB` | `mesasrestaurante` | Base de datos de práctica |
| `MONGODB_COLLECTION_MESAS` | `mesas` | Catálogo de mesas |
| `MONGODB_COLLECTION_RESERVAS` | `reservas` | Reservas |

Usa colecciones de práctica, distintas de otros proyectos. No compartas `.env` ni captures la URI.

Al crear una mesa, MongoDB guarda por ejemplo:

```json
{
  "_id": 4,
  "numero": 4,
  "nombre": "Terraza",
  "capacidad": 4,
  "fecha_creada": "2026-12-18T00:00:00.000Z"
}
```

Al crear una reserva, el servidor asigna `id` y guarda `inicio` y `fin` en UTC.

## Ejecutar la API

```bash
python -m uvicorn app.main:app --reload
```

Espera `Application startup complete` y abre:

- Documentación interactiva: http://127.0.0.1:8000/docs
- Mesas: http://127.0.0.1:8000/mesas
- Reservas: http://127.0.0.1:8000/reservas

Detén el servidor con `Ctrl+C`. Si cambias el `.env`, reinicia el servidor.

### Probar desde `/docs`

1. **POST /mesas** con `ejemplos/01-crear-mesa.json` (`201`).
2. **POST /reservas** con `ejemplos/02-reserva-valida.json` (`201`).
3. **POST /reservas** con `ejemplos/03-reserva-cruce.json` (`409`; la primera reserva permanece).
4. **POST /reservas** con `ejemplos/04-reserva-contigua.json` (`201`).
5. **POST /reservas** con `ejemplos/05-reserva-capacidad.json` (`422`; no se guarda).
6. **DELETE /mesas/4** mientras existan reservas (`409`).

Usa solo datos ficticios.

## Pruebas locales

MongoDB se simula en memoria con `mongomock`. Identifica ese resultado como simulación, no como Atlas.

```bash
python -m pytest -q
```

La muestra de CI está en `.github/workflows/tests.yml` y corre las mismas pruebas. Ese Action no publica el servicio.

## Despliegue

Para publicar en Railway desde GitHub, sigue `DESPLIEGUE.md`. Las Variables del servicio remoto reemplazan al `.env` local; nunca subas secretos al repositorio.

Servicio publicado:

| Recurso | URL |
| --- | --- |
| Docs (Swagger) | https://reservas-mesas-production.up.railway.app/docs |
| Mesas | https://reservas-mesas-production.up.railway.app/mesas |
| Reservas | https://reservas-mesas-production.up.railway.app/reservas |

Usa `https://`. La dirección base `https://reservas-mesas-production.up.railway.app` responde `{"detail":"Not Found"}` porque esta API no tiene página de inicio en `/`. Abre `/docs`, `/mesas` o `/reservas`.

Repositorio: https://github.com/edgarestebens/reservas-mesas

## Alcance pendiente

Este corte cubre CRUD, validaciones, regla de cruce y capacidad, persistencia MongoDB, pruebas, CI y este README. Queda pendiente la operación protegida: identidad, token y permisos.
