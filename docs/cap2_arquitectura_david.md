# Capítulo 2. Arquitectura del Sistema y Diseño Técnico

## 2.1 Modelo Arquitectónico Utilizado

El desarrollo de **TurnoFlow**, sistema multiplataforma para la gestión de turnos y citas en un **Centro de Servicios en Bogotá**, se ejecutó bajo el **Modelo Incremental**, permitiendo entregar valor verificable en ciclos cortos e independientes sobre una misma fuente de verdad relacional. Cada incremento incorporó un componente funcional completo y validado antes de habilitar el siguiente:

1. **Incremento 1 (Base de datos y núcleo API REST):** diseño del esquema relacional idempotente en PostgreSQL 15+ (`database/schema.sql` y `database/seed.sql`), implementación del servicio central FastAPI en cuatro capas (`backend/app/`), autenticación JWT, control de acceso por roles (RBAC), cola priorizada, máquina de estados de turnos y suite automatizada de pruebas de integración con `pytest`.
2. **Incremento 2 (Portal Web Cliente):** construcción del cliente web orientado a la ciudadanía (`web/`) en HTML5, CSS3 y JavaScript puro para registro, inicio de sesión, consulta de servicios, reserva y cancelación de turnos propios.
3. **Incremento 3 (Panel de Escritorio de Recepción y Administración):** implementación de la aplicación de escritorio en Python con Tkinter (`desktop/`), orientada al monitoreo tabular de turnos y gestión operativa en sede, empaquetable como ejecutable `.exe` mediante PyInstaller.
4. **Incremento 4 (Aplicación Móvil Operario e integración en nube):** desarrollo del cliente nativo Android en Kotlin y Jetpack Compose (`mobile/`) enfocado en el rol `operario` (agenda, transiciones de estado y observaciones), integrado con la instancia productiva desplegada en Render y conectada a la base de datos única en Neon.

De forma complementaria al ciclo incremental, la estructura técnica del sistema se documentó mediante vistas del **Modelo C4** (niveles de Contenedores y Componentes) y diagramas **UML** (Despliegue y Secuencia). Esta combinación permitió alinear explícitamente los requerimientos funcionales (priorización de atención `urgente > preferencial > normal`, control de estados y trazabilidad por usuario) con los requerimientos no funcionales (seguridad criptográfica, consistencia transaccional, portabilidad multiplataforma y resiliencia ante latencias de red).

---

## 2.2 Tipo de Arquitectura Utilizada

En el nivel macro, TurnoFlow adopta una **arquitectura Cliente–Servidor en tres capas** claramente desacopladas:

- **Capa de presentación multiplataforma:** integrada por tres clientes especializados según el rol operativo (Portal Web Cliente, Panel de Escritorio Recepción/Admin y Aplicación Móvil Operario).
- **Capa de lógica de negocio y exposición de servicios:** materializada en un servicio REST único construido con FastAPI y publicado bajo HTTPS en Render (`https://turnoflow-api-ie33.onrender.com`).
- **Capa de persistencia:** conformada por una única base de datos relacional PostgreSQL 15+ gestionada en Neon, con respaldo automático a SQLite exclusivamente para pruebas locales aisladas cuando la variable `DATABASE_URL` no se encuentra definida.

En el nivel micro, el backend implementa una **arquitectura interna por capas (cuatro capas)**: Presentación, Aplicación, Dominio e Infraestructura, apoyada por un módulo transversal de configuración y criptografía (`app/core/`).

### Ventajas y compromisos técnicos (*trade-offs*)

La centralización de la lógica en una sola API REST y un único motor relacional ofrece ventajas determinantes para el dominio de atención ciudadana:

- **Consistencia inmediata:** cualquier creación, llamado o cierre de turno ejecutado desde un cliente se refleja de forma inmediata en los demás canales al consultar la misma instancia PostgreSQL.
- **Seguridad unificada:** la emisión de tokens JWT (HS256), la verificación de contraseñas y la autorización RBAC residen exclusivamente en el servidor, evitando exposiciones de reglas sensibles en los clientes.
- **Cero duplicación de lógica de negocio:** las restricciones de cola prioritaria, validación de horarios y transiciones de estado se ejecutan en un único punto, reduciendo el riesgo de divergencia funcional.

Como contrapartida técnica, esta arquitectura introduce tres compromisos explícitos que fueron evaluados durante el diseño:

- **Dependencia de conectividad:** al no incorporar sincronización local ni modo *offline*, las operaciones de escritura requieren acceso activo a la red para garantizar consistencia transaccional.
- **Latencia por inicio en frío (*cold start*):** el despliegue en la capa gratuita de Render suspende el contenedor tras periodos de inactividad, lo que puede introducir demoras iniciales en la primera solicitud HTTP; este efecto se mitiga en el cliente móvil mediante tiempos de espera de 60 segundos y retroalimentación visual al usuario.
- **Punto único de fallo:** la disponibilidad total del ecosistema depende de la salud del servicio FastAPI en Render y de la instancia gestionada en Neon, mitigado mediante verificación automática en `/health` y manejo defensivo de errores de integridad.

---

## 2.3 Descripción de la Estructura Arquitectónica y Relación Modular

El proyecto se organiza como un monorrepositorio que concentra código fuente, scripts SQL, pruebas y documentación contractual:

- `database/`: scripts SQL idempotentes (`schema.sql`, `seed.sql`) para PostgreSQL 15+.
- `backend/`: API REST FastAPI (`app/presentation/`, `app/application/`, `app/domain/`, `app/infrastructure/`, `app/core/`), pruebas (`tests/test_api.py`) y manifiesto de despliegue (`render.yaml`).
- `web/`: Portal Cliente (HTML5, CSS3 y JavaScript puro mediante `Fetch API`).
- `desktop/`: Panel de Recepción y Administración en Python con Tkinter (compilable a `.exe` con PyInstaller).
- `mobile/`: Aplicación Móvil Operario en Kotlin con Jetpack Compose (compilable a `.apk`).
- `docs/`: contrato REST (`api_contract.md`), colección de pruebas Postman (`turnoflow_postman_collection.json`) y diagramas arquitectónicos (`docs/diagramas/`).

### Flujo de dependencias y contrato REST/JSON

Los routers de la capa de **Presentación** (`health`, `auth`, `usuarios`, `servicios` y `turnos`) validan la entrada mediante esquemas Pydantic v2, resuelven la identidad autenticada con cabecera `Authorization: Bearer <access_token>` y delegan cada operación a la capa de **Aplicación** (`AuthService`, `ServicioService`, `TurnoService`). Esta capa ejecuta las reglas de negocio y la máquina de estados utilizando las entidades y enumeraciones del **Dominio**, y persiste mediante los repositorios de **Infraestructura** basados en SQLAlchemy 2.0.

El contrato `docs/api_contract.md` expone **19 rutas REST** en formato `application/json` (UTF-8), con códigos de estado estandarizados: `200`/`201` para operaciones exitosas, `400` para reglas de negocio incumplidas, `401` ante credenciales o tokens inválidos, `403` por permisos insuficientes, `404` cuando un recurso o turno pendiente no existe, `409` ante conflictos de unicidad o agenda y `422` ante errores de validación sintáctica.

La **Fig. 1** ilustra la vista C4 de contenedores y componentes, detallando la comunicación entre los tres clientes y las cuatro capas internas del backend hacia PostgreSQL.

```text
[Insertar imagen exportada de docs/diagramas/01_c4_contenedores_componentes.mmd]
Fig. 1. Diagrama C4 de contenedores y componentes de la arquitectura multiplataforma TurnoFlow.
```

La **Fig. 2** presenta el diagrama UML de despliegue físico, identificando los nodos de ejecución finales (navegador ciudadano, estación Windows con ejecutable `.exe` y dispositivo Android con paquete `.apk`), el contenedor Python en Render y el SGBD gestionado en Neon.

```text
[Insertar imagen exportada de docs/diagramas/02_despliegue.mmd]
Fig. 2. Diagrama de despliegue físico del sistema TurnoFlow en entorno de producción.
```

La **Fig. 3** modela mediante un diagrama de secuencia UML la trazabilidad completa de un turno en el Centro de Servicios en Bogotá: creación desde el portal web por el cliente (`POST /api/v1/turnos`), monitoreo y gestión desde escritorio por recepción (`GET /api/v1/turnos` y `PATCH /api/v1/turnos/{id}/estado`) y atención hasta el cierre terminal desde la aplicación móvil del operario (`en_atencion` a `atendido`).

```text
[Insertar imagen exportada de docs/diagramas/03_secuencia_turno_e2e.mmd]
Fig. 3. Diagrama de secuencia punta a punta del ciclo de vida de un turno entre los tres clientes y PostgreSQL.
```

---

## 2.4.1 Implementación del Backend y Base de Datos (FastAPI + PostgreSQL)

El punto de entrada `backend/app/main.py` inicializa la aplicación FastAPI, registra el middleware CORS, configura el ciclo de vida (`lifespan`) para preparar el esquema cuando opera en entorno local/SQLite, traduce excepciones de dominio (`AppError`) a respuestas JSON uniformes y acopla los cinco enrutadores funcionales (`health`, `auth`, `usuarios`, `servicios` y `turnos`).

En el plano de seguridad (`backend/app/core/security.py`), el almacenamiento de contraseñas emplea **PBKDF2-HMAC-SHA256** con **260 000 iteraciones**, *salt* aleatorio de 16 bytes y comparación en tiempo constante (`hmac.compare_digest`), evitando dependencias nativas compiladas en el despliegue. La sesión sin estado se soporta mediante **PyJWT** con firma simétrica **HS256**, incluyendo identificador de sujeto (`sub`), rol (`rol`), marca de emisión (`iat`) y expiración (`exp`).

En la capa de persistencia (`database/schema.sql`), el modelo relacional define tres entidades normalizadas (`usuarios`, `servicios` y `turnos`) con restricciones `CHECK` sobre roles, duraciones positivas, prioridades (`normal`, `preferencial`, `urgente`) y estados válidos (`pendiente`, `en_atencion`, `atendido`, `cancelado`, `no_presentado`). Tres disparadores `BEFORE UPDATE` ejecutan `fn_actualizar_timestamp()` para mantener auditada la columna `actualizado_en`. Además, el índice compuesto `idx_turnos_cola` optimiza la extracción priorizada y el índice único parcial `uq_turnos_operario_horario_activo` impide asignar dos turnos activos al mismo operario en la misma marca temporal.

La lógica transaccional de `backend/app/application/services/turno_service.py` controla la máquina de estados (`ALLOWED_TRANSITIONS`) y protege las operaciones de escritura frente a colisiones concurrentes de unicidad mediante captura explícita de `IntegrityError`, reversión de sesión (`rollback`) y respuesta controlada HTTP `409`, evitando errores `500` durante la operación simultánea:

```python
    def _persist_or_conflict(self, operation: Callable[[], Turno]) -> Turno:
        try:
            return operation()
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Conflicto de horario o código de turno duplicado. Intenta nuevamente.",
            ) from exc
```

---

## 2.4.4 Implementación de la Aplicación Móvil (Kotlin + Jetpack Compose)

El cliente móvil Android (`mobile/app/src/main/java/com/turnoflow/mobile/`) fue construido en **Kotlin** con interfaz declarativa **Jetpack Compose (Material 3)** y se restringe operativamente a los roles `operario` y `admin`, garantizando la separación de responsabilidades respecto al portal web ciudadano. Su organización interna reproduce la modularidad por capas mediante inyección manual de dependencias:

- **`core/`:** define la URL base de producción y el tiempo de espera de 60 segundos (`ApiConfig.kt`), instancia `OkHttpClient`, `Retrofit`, los interceptores y repositorios de forma centralizada (`AppContainer.kt`), y administra la persistencia local del token JWT y metadatos de sesión (`SessionManager.kt`).
- **`data/remote/`:** declara los endpoints consumidos con Retrofit 2 (`TurnoFlowApi.kt`: `login`, `me`, `getTurnos`, `getTurnoById` y `updateTurnoEstado`), adjunta automáticamente la cabecera `Authorization: Bearer <token>` (`AuthInterceptor.kt`), decodifica el campo `detail` de errores HTTP (`ApiErrorParser.kt`) y mapea los DTOs con el contrato Pydantic del backend.
- **`data/repository/`:** encapsula las llamadas de red en un resultado sellado (`ApiResult.kt`), valida el rol permitido en `AuthRepository.kt` y gestiona en `TurnoRepository.kt` la expiración de sesión (`HTTP 401`) junto con mensajes legibles para errores `400`, `403`, `404`, `409`, `422` y tiempos de espera agotados (`SocketTimeoutException`).
- **`domain/model/`:** concentra los modelos de negocio (`Turno`, `UserSession`, `RolUsuario`, `PrioridadTurno` y `EstadoTurno`), replicando las transiciones válidas del servidor para impedir desde la interfaz acciones ilegales sobre estados terminales.
- **`ui/`:** implementa la navegación de tres pantallas (`LoginScreen`, `TurnosListScreen` con chips de filtro por estado y `TurnoDetailScreen` con registro de observaciones y transiciones permitidas) desacoplada del ciclo de vida mediante `ViewModel` y `AppNavigation.kt`, que redirige reactivamente al inicio de sesión ante un evento de token expirado.

La sincronización exacta de la máquina de estados entre cliente móvil y servidor se garantiza en `EstadoTurno.kt`:

```kotlin
    companion object {
        val TERMINAL_STATES: Set<EstadoTurno> = setOf(
            ATENDIDO,
            CANCELADO,
            NO_PRESENTADO,
        )

        val ALLOWED_TRANSITIONS: Map<EstadoTurno, List<EstadoTurno>> = mapOf(
            PENDIENTE to listOf(EN_ATENCION, CANCELADO, NO_PRESENTADO),
            EN_ATENCION to listOf(ATENDIDO, CANCELADO, NO_PRESENTADO),
            ATENDIDO to emptyList(),
            CANCELADO to emptyList(),
            NO_PRESENTADO to emptyList(),
        )

        fun fromApiValue(value: String?): EstadoTurno? =
            entries.firstOrNull { it.apiValue.equals(value?.trim(), ignoreCase = true) }
    }
```

La compilación del paquete instalable (`app-debug.apk`) y la verificación automatizada de deserialización de DTOs y reglas de transición de estado se ejecutan mediante Gradle (`gradlew.bat testDebugUnitTest` y `gradlew.bat assembleDebug`).
