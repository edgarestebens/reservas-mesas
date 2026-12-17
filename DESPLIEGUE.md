# Desplegar en Railway desde GitHub

Guía de práctica, no garantía de alojamiento permanente. Verifica el plan y el crédito de TU cuenta antes de iniciar.

## Preparar

1. Ejecuta `python -m pytest -q` localmente. Revisa que el repositorio contenga `.gitignore`, `.env.example`, `requirements.txt` y `railway.json`; que NO incluya `.env`, `.venv` ni credenciales.
2. Repositorio: https://github.com/edgarestebens/reservas-mesas
3. Comprueba la configuración de Atlas para una base y colecciones de práctica. No amplíes permisos ni acceso de red sin entender el alcance.

## Crear servicio

1. Railway → New Project → Deploy from GitHub repo → selecciona el repositorio `reservas-mesas`.
2. Configura la raíz del servicio en la raíz del repositorio. Railway debe detectar Python; `.python-version` fija la serie usada por el servicio.
3. En Variables configura `MONGODB_URI`, `MONGODB_DB=mesasrestaurante`, `MONGODB_COLLECTION_MESAS=mesas` y `MONGODB_COLLECTION_RESERVAS=reservas`. Los nombres `MONGODB_USERNAME` y `MONGODB_PASSWORD` se conservan si los utilizas en tu configuración, pero la API conecta con la URI completa. Copia los valores solo al panel privado. No muestres el panel durante la clase.
4. Usa una URI de práctica propia del entorno remoto. No publiques sus valores. No copies la URI de tests: las pruebas no usan Atlas.
5. El inicio definido en `railway.json` es:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

`0.0.0.0` permite que el servicio reciba tráfico dentro del contenedor. `$PORT` lo entrega Railway. No usar `--reload` en el servicio remoto.

6. Despliega y revisa Build Logs y Deploy Logs. El healthcheck `GET /mesas` solo pasa si la aplicación inicia y puede consultar MongoDB. Un build exitoso no demuestra una aplicación disponible.
7. En Settings → Networking → Generate Domain crea la URL HTTPS. Comprueba `/docs`, `GET /mesas` y `GET /reservas`. Este corte no pide token.
8. Desde Swagger, crea una mesa y una reserva ficticias. Usa solo datos sintéticos. No confundas la página `/docs` visible con CRUD persistente comprobado.

## Verificar persistencia y alcance

Crea una mesa y una reserva ficticias. Vuelve a consultarlas desde la URL pública. Reinicia el servicio solo durante el ensayo y vuelve a consultar el mismo número y el mismo id: MongoDB debe conservarlos. Elimina exclusivamente los registros creados por el ensayo y verifica 404.

Si la conexión remota falla, comprueba el acceso de red de Atlas para la salida del servicio. No desactives TLS ni abras una regla global por ensayo y error. El plan puede limitar conexiones de salida o direcciones estáticas; revisa su documentación. Registra el despliegue como pendiente si la cuenta o la red no permiten completarlo.

## Lectura de fallos

- Build falla: revisar primera excepción útil e instalación de dependencias.
- Healthcheck falla: comprobar Variables, URI, permisos, IP y red. No compartir logs con secretos.
- Servicio detenido: revisar crédito y condiciones vigentes antes de cambiar de plan.

## GitHub Actions

El workflow `.github/workflows/tests.yml` ejecuta `pytest` en Python 3.13 y 3.14 en cada `push` y `pull_request`. No despliega a Railway; Railway se conecta al repositorio de GitHub por separado.

Fuentes: https://railway.com/guides/fastapi y https://docs.railway.com/pricing/plans .
