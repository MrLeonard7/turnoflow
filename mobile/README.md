# Cliente Móvil Android — TurnoFlow (Rol Operario)

Aplicación móvil nativa en **Kotlin + Jetpack Compose (Material 3)** correspondiente al **Incremento 4** del sistema **TurnoFlow**, orientada exclusivamente a la operación y atención de turnos en piso por parte de usuarios con rol `operario` (y `admin` para pruebas/demostración).

---

## Arquitectura interna (Cap. 2.4 — Documento IEEE)

La aplicación sigue una arquitectura modular por capas dentro del paquete `com.turnoflow.mobile`, con inyección manual de dependencias (`AppContainer` + `ViewModelProvider.Factory`) para mantener un diseño limpio, determinista y sin sobreingeniería:

```text
com.turnoflow.mobile/
├── TurnoFlowApplication.kt          # Inicializa AppContainer a nivel de aplicación
├── MainActivity.kt                  # Punto de entrada Jetpack Compose (edge-to-edge)
├── core/
│   ├── ApiConfig.kt                 # URL de producción, timeouts (60 s) y constantes de UI
│   ├── AppContainer.kt              # Contenedor manual de dependencias (OkHttp, Retrofit, repositorios)
│   └── SessionManager.kt            # Persistencia de JWT y datos básicos en SharedPreferences
├── data/
│   ├── remote/
│   │   ├── TurnoFlowApi.kt          # Interfaz Retrofit 2 (/api/v1/auth/login, /api/v1/turnos)
│   │   ├── AuthInterceptor.kt       # Inyección automática de cabecera Authorization: Bearer <JWT>
│   │   ├── ApiErrorParser.kt        # Decodificación segura de errores HTTP ({ "detail": ... })
│   │   └── dto/                     # DTOs empatados 1:1 con backend/app/domain/schemas.py
│   │       ├── LoginRequestDto.kt
│   │       ├── TokenResponseDto.kt
│   │       ├── UsuarioResponseDto.kt
│   │       ├── TurnoResponseDto.kt
│   │       └── TurnoEstadoUpdateRequestDto.kt
│   └── repository/
│       ├── ApiResult.kt             # Resultado tipado (Success, Unauthorized, Error)
│       ├── AuthRepository.kt        # Autenticación, validación de rol y cierre de sesión
│       └── TurnoRepository.kt       # Consulta y actualización de estado con manejo de HTTP 401/403/400/409
├── domain/
│   └── model/
│       ├── EstadoTurno.kt           # Máquina de estados y transiciones válidas (turno_service.py)
│       ├── PrioridadTurno.kt        # Prioridades oficiales (normal, preferencial, urgente)
│       ├── RolUsuario.kt            # Roles del sistema y restricción de acceso móvil
│       ├── Turno.kt                 # Modelo de dominio con formateo seguro de fechas ISO-8601
│       └── UserSession.kt           # Perfil activo del operario autenticado
└── ui/
    ├── theme/                       # Esquema de color Material 3 y tipografía
    ├── navigation/
    │   └── AppNavigation.kt         # NavHost de 3 pantallas y redirección reactiva ante HTTP 401
    ├── login/
    │   ├── LoginScreen.kt           # Pantalla 1: Autenticación y precarga discreta de demo
    │   └── LoginViewModel.kt        # Estado y validación de inicio de sesión
    └── turnos/
        ├── TurnosListScreen.kt      # Pantalla 2: Agenda de turnos y chips de filtro por estado
        ├── TurnoDetailScreen.kt     # Pantalla 3: Detalle, observación y transiciones válidas
        ├── TurnosComponents.kt      # Badges semánticos de estado y prioridad
        └── TurnosViewModel.kt       # Estado compartido de agenda y gestión de transiciones
```

### Decisiones técnicas clave

- **Conectividad resiliente (Render Free Tier):** `OkHttpClient` configurado con timeouts de **60 segundos** (`connectTimeout`, `readTimeout`, `writeTimeout`) y retroalimentación visible en pantalla mientras despierta el backend.
- **Seguridad y control de sesión:** El token JWT se adjunta automáticamente mediante `AuthInterceptor`. Cualquier respuesta `401 Unauthorized` en endpoints protegidos limpia `SessionManager` y redirige al login sin cerrar la aplicación.
- **Consistencia de dominio:** La pantalla de detalle habilita únicamente las transiciones permitidas por la máquina de estados del backend (`pendiente` -> `en_atencion | cancelado | no_presentado`; `en_atencion` -> `atendido | cancelado | no_presentado`; estados terminales bloqueados).

---

## Entorno de producción y credenciales de prueba

- **API REST en producción:** `https://turnoflow-api-ie33.onrender.com`
- **Usuario Operario (demo):** `operario1@turnoflow.co`
- **Contraseña (demo):** `TurnoFlow123*`
- **Roles permitidos en la app móvil:** `operario` y `admin` (los usuarios con rol `cliente` reciben aviso informativo para usar el portal web).

---

## Compilación del `.apk` y pruebas unitarias

Desde la carpeta `mobile/` en Windows PowerShell:

```powershell
# 1. Ejecutar pruebas unitarias (deserialización de DTOs y máquina de estados)
.\gradlew.bat testDebugUnitTest

# 2. Compilar el APK de depuración instalable
.\gradlew.bat assembleDebug
```

El artefacto compilado se genera en:

```text
mobile/app/build/outputs/apk/debug/app-debug.apk
```
