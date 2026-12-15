-- =============================================================================
-- TurnoFlow — Datos semilla iniciales (PostgreSQL 15+)
-- Script idempotente apto para Supabase, Neon o PostgreSQL local.
--
-- Cuentas de prueba (hash PBKDF2-HMAC-SHA256, 260000 iteraciones):
--   admin@turnoflow.co        -> Admin123!     (rol: admin)
--   operador@turnoflow.co     -> Operador123!  (rol: operador)
--   maria.gomez@turnoflow.co  -> Cliente123!   (rol: cliente)
--   carlos.rojas@turnoflow.co -> Cliente123!   (rol: cliente)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Usuarios iniciales
-- -----------------------------------------------------------------------------
INSERT INTO usuarios (
    nombre_completo,
    documento_identidad,
    correo,
    telefono,
    password_hash,
    rol,
    activo
)
VALUES
    (
        'Laura Mendoza',
        '1010100001',
        'admin@turnoflow.co',
        '+57 3001000001',
        'pbkdf2_sha256$260000$9c96b9b2584c7e853e30a2dfbce8c233$3d6ecd200a3ffa4b78431b93da66e05751f074eccdf3ac10d2b80323c23a405d',
        'admin',
        TRUE
    ),
    (
        'Andres Castañeda',
        '1010100002',
        'operador@turnoflow.co',
        '+57 3001000002',
        'pbkdf2_sha256$260000$5aa9dd58245ee7213e48db29fdba19a6$baa71442b146da05906c1a2d02ecea98605cd27f38dd6e6ab9a33145cb553bf5',
        'operador',
        TRUE
    ),
    (
        'Maria Fernanda Gomez',
        '1020304050',
        'maria.gomez@turnoflow.co',
        '+57 3102003040',
        'pbkdf2_sha256$260000$da0effb9fa1974002b24db69e5b598f5$8356b6e88474dd4e14f9dc76f3babd2bc065a5c7ca3a8b1779cb16223e50e974',
        'cliente',
        TRUE
    ),
    (
        'Carlos Eduardo Rojas',
        '1030405060',
        'carlos.rojas@turnoflow.co',
        '+57 3113004050',
        'pbkdf2_sha256$260000$aacf7a0e19b563f3586e2175c6a73372$bf7fbb1350352afef38ddf8ce66a6b1a2db95b86576d9d058eff4b60383dae3e',
        'cliente',
        TRUE
    )
ON CONFLICT (correo) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 2. Servicios del centro de atención en Bogotá
-- -----------------------------------------------------------------------------
INSERT INTO servicios (
    codigo,
    nombre,
    descripcion,
    duracion_estimada_min,
    modulo_atencion,
    activo
)
VALUES
    (
        'ATN',
        'Atención General',
        'Orientación ciudadana, información de trámites y radicación básica en sede Bogotá.',
        15,
        'Módulo 1',
        TRUE
    ),
    (
        'CAJ',
        'Pagos y Facturación',
        'Recaudo en caja, validación de comprobantes y acuerdos de pago.',
        10,
        'Módulo 2',
        TRUE
    ),
    (
        'DOC',
        'Radicación de Documentos',
        'Recepción, digitalización y entrega de certificados y expedientes.',
        20,
        'Módulo 3',
        TRUE
    ),
    (
        'SOP',
        'Soporte Técnico Presencial',
        'Revisión técnica de equipos, activación de credenciales y asistencia especializada.',
        25,
        'Módulo 4',
        TRUE
    ),
    (
        'PQR',
        'Peticiones, Quejas y Reclamos',
        'Gestión formal de PQRSD con seguimiento de radicado.',
        20,
        'Módulo 5',
        TRUE
    )
ON CONFLICT (codigo) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 3. Turnos de ejemplo (idempotentes por codigo_turno)
-- -----------------------------------------------------------------------------
INSERT INTO turnos (
    codigo_turno,
    usuario_id,
    servicio_id,
    operador_id,
    estado,
    prioridad,
    fecha_programada,
    llamado_en,
    finalizado_en,
    observaciones
)
SELECT
    'ATN-001',
    u.id,
    s.id,
    op.id,
    'en_atencion',
    'normal',
    NOW() - INTERVAL '15 minutes',
    NOW() - INTERVAL '5 minutes',
    NULL,
    'Consulta general de requisitos de trámite.'
FROM usuarios u
CROSS JOIN servicios s
LEFT JOIN usuarios op ON op.correo = 'operador@turnoflow.co'
WHERE u.correo = 'maria.gomez@turnoflow.co'
  AND s.codigo = 'ATN'
ON CONFLICT (codigo_turno) DO NOTHING;

INSERT INTO turnos (
    codigo_turno,
    usuario_id,
    servicio_id,
    operador_id,
    estado,
    prioridad,
    fecha_programada,
    llamado_en,
    finalizado_en,
    observaciones
)
SELECT
    'CAJ-001',
    u.id,
    s.id,
    NULL,
    'pendiente',
    'preferencial',
    NOW() - INTERVAL '10 minutes',
    NULL,
    NULL,
    'Pago de factura mensual con atención preferencial.'
FROM usuarios u
CROSS JOIN servicios s
WHERE u.correo = 'carlos.rojas@turnoflow.co'
  AND s.codigo = 'CAJ'
ON CONFLICT (codigo_turno) DO NOTHING;

INSERT INTO turnos (
    codigo_turno,
    usuario_id,
    servicio_id,
    operador_id,
    estado,
    prioridad,
    fecha_programada,
    llamado_en,
    finalizado_en,
    observaciones
)
SELECT
    'DOC-001',
    u.id,
    s.id,
    op.id,
    'atendido',
    'normal',
    NOW() - INTERVAL '1 hour',
    NOW() - INTERVAL '50 minutes',
    NOW() - INTERVAL '35 minutes',
    'Entrega de certificado radicado.'
FROM usuarios u
CROSS JOIN servicios s
LEFT JOIN usuarios op ON op.correo = 'operador@turnoflow.co'
WHERE u.correo = 'carlos.rojas@turnoflow.co'
  AND s.codigo = 'DOC'
ON CONFLICT (codigo_turno) DO NOTHING;
