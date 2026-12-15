# Cliente Web — TurnoFlow

Módulo inicial del cliente Web para consumo de la API REST de TurnoFlow mediante `fetch` nativo.

## Archivos incluidos

- `index.html`: interfaz mínima funcional para verificar estado de la API, iniciar sesión, consultar el catálogo de servicios, visualizar el tablero público de cola y solicitar un turno.
- `ejemplo_fetch.js`: lógica desacoplada de peticiones HTTP (`GET /health`, `POST /api/v1/auth/login`, `GET /api/v1/servicios`, `GET /api/v1/turnos/cola`, `POST /api/v1/turnos`).

## Ejecución local

1. Levante el backend FastAPI en `http://127.0.0.1:8000` (ver `../backend/`).
2. Sirva esta carpeta con un servidor estático para evitar restricciones de origen `file://`:

```bash
cd web
python -m http.server 5500
```

3. Abra `http://127.0.0.1:5500` en el navegador y pruebe con las credenciales seed (`maria.gomez@turnoflow.co` / `TurnoFlow123*` o registre un nuevo usuario desde `/docs`).
