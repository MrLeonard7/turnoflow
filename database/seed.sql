-- =============================================================================
-- TurnoFlow — Datos semilla iniciales (PostgreSQL 15+)
-- Script idempotente apto para Supabase, Neon o PostgreSQL local.
-- Alineado 1:1 con backend/app/infrastructure/seed_db.py.
--
-- Cuentas de prueba (hash PBKDF2-HMAC-SHA256, 260000 iteraciones):
--   Contraseña común para todas las cuentas seed: TurnoFlow123*
--   recepcion@turnoflow.co    -> rol: admin
--   operario1@turnoflow.co    -> rol: operario
--   operario2@turnoflow.co    -> rol: operario
--   maria.gomez@turnoflow.co  -> rol: cliente
--   carlos.rojas@turnoflow.co -> rol: cliente
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Usuarios iniciales (5 cuentas)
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
        'Recepcion TurnoFlow',
        '1010100001',
        'recepcion@turnoflow.co',
        '+57 3001000001',
        'pbkdf2_sha256$260000$0918868ae72cd606266e58a875fa814e$91fad74629490d69050df3ca375795be9c759f66ce92089d11546b78b2c0d9e7',
        'admin',
        TRUE
    ),
    (
        'Andres Castaneda',
        '1010100002',
        'operario1@turnoflow.co',
        '+57 3001000002',
        'pbkdf2_sha256$260000$f734d4dd25adfb5fe2bc6bb75407f984$241a95cdaf2237990eb2f7fe102d9ffa1799b99fb86893717630b7ad98eea62b',
        'operario',
        TRUE
    ),
    (
        'Juliana Morales',
        '1010100003',
        'operario2@turnoflow.co',
        '+57 3001000003',
        'pbkdf2_sha256$260000$ad019ad662212f9cec5ccf3226deedd9$fc00f5dafeec44eef2d0eafc2e33f5ef97c90db5346b849f86b97b3f15d0ae44',
        'operario',
        TRUE
    ),
    (
        'Maria Fernanda Gomez',
        '1020304050',
        'maria.gomez@turnoflow.co',
        '+57 3102003040',
        'pbkdf2_sha256$260000$e9a3e5ea1a4e484edaf3f36e6a52d80a$cc0480a567b8527b423d171c4e5145145f906c36a93ad52be3d6405130b02e92',
        'cliente',
        TRUE
    ),
    (
        'Carlos Eduardo Rojas',
        '1030405060',
        'carlos.rojas@turnoflow.co',
        '+57 3113004050',
        'pbkdf2_sha256$260000$53fbe253d7d742d19ecd5f1c45007e93$e7f8fb4a41d7f736ad9277bbce7f33adda3de9019d8aac427c964eadbda0d0d7',
        'cliente',
        TRUE
    )
ON CONFLICT (correo) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 2. Servicios del centro de atención en Bogotá (4 servicios)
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
    )
ON CONFLICT (codigo) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 3. Turnos de ejemplo (3 turnos idempotentes por codigo_turno)
-- -----------------------------------------------------------------------------
INSERT INTO turnos (
    codigo_turno,
    usuario_id,
    servicio_id,
    operario_id,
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
    TIMESTAMPTZ '2026-12-15 14:00:00+00',
    TIMESTAMPTZ '2026-12-15 14:05:00+00',
    NULL,
    'Consulta general de requisitos de trámite.'
FROM usuarios u
CROSS JOIN servicios s
LEFT JOIN usuarios op ON op.correo = 'operario1@turnoflow.co'
WHERE u.correo = 'maria.gomez@turnoflow.co'
  AND s.codigo = 'ATN'
ON CONFLICT (codigo_turno) DO NOTHING;

INSERT INTO turnos (
    codigo_turno,
    usuario_id,
    servicio_id,
    operario_id,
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
    op.id,
    'pendiente',
    'preferencial',
    TIMESTAMPTZ '2026-12-15 14:15:00+00',
    NULL,
    NULL,
    'Pago de factura mensual con atención preferencial.'
FROM usuarios u
CROSS JOIN servicios s
LEFT JOIN usuarios op ON op.correo = 'operario2@turnoflow.co'
WHERE u.correo = 'carlos.rojas@turnoflow.co'
  AND s.codigo = 'CAJ'
ON CONFLICT (codigo_turno) DO NOTHING;

INSERT INTO turnos (
    codigo_turno,
    usuario_id,
    servicio_id,
    operario_id,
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
    TIMESTAMPTZ '2026-12-15 13:00:00+00',
    TIMESTAMPTZ '2026-12-15 13:10:00+00',
    TIMESTAMPTZ '2026-12-15 13:25:00+00',
    'Entrega de certificado radicado.'
FROM usuarios u
CROSS JOIN servicios s
LEFT JOIN usuarios op ON op.correo = 'operario1@turnoflow.co'
WHERE u.correo = 'carlos.rojas@turnoflow.co'
  AND s.codigo = 'DOC'
ON CONFLICT (codigo_turno) DO NOTHING;
