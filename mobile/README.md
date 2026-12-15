# Cliente Móvil — TurnoFlow

Guía de arranque mínimo para el desarrollo del cliente móvil (Flutter, React Native o Android nativo) conectado a la API REST compartida de TurnoFlow.

## Configuración de `API_BASE_URL`

Según el entorno de ejecución del dispositivo o emulador, configure la URL base de la API:

- **Emulador Android (AVD) apuntando al backend local:** `http://10.0.2.2:8000`
- **Simulador iOS apuntando al backend local:** `http://127.0.0.1:8000`
- **Dispositivo físico en la misma red Wi-Fi:** `http://<IP_LAN_DEL_EQUIPO>:8000`
- **Entorno en la nube (Render):** `https://<tu-servicio>.onrender.com`

## Cabeceras HTTP estándar

Todas las peticiones deben enviar y aceptar JSON:

```http
Content-Type: application/json
Accept: application/json
```

Para rutas protegidas, incluya el token JWT retornado por `/api/v1/auth/login` o `/api/v1/auth/register`:

```http
Authorization: Bearer <access_token>
```

## Flujo prioritario para el Incremento 1

1. **Verificación inicial:** `GET /health`
2. **Registro o login del ciudadano:** `POST /api/v1/auth/register` y `POST /api/v1/auth/login`
3. **Catálogo de servicios en Bogotá:** `GET /api/v1/servicios?solo_activos=true`
4. **Solicitud de turno:** `POST /api/v1/turnos`
5. **Mis turnos y cancelación:** `GET /api/v1/turnos` y `PATCH /api/v1/turnos/{id}/estado` (`{"estado": "cancelado"}`)
6. **Pantalla de cola en vivo:** `GET /api/v1/turnos/cola`

## Referencia de contrato

Consulte [docs/api_contract.md](../docs/api_contract.md) y la colección [docs/turnoflow_postman_collection.json](../docs/turnoflow_postman_collection.json) para validar los esquemas exactos de petición y respuesta.
