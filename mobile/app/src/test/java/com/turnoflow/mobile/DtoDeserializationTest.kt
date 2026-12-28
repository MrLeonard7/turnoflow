package com.turnoflow.mobile

import com.google.gson.Gson
import com.turnoflow.mobile.data.remote.ApiErrorParser
import com.turnoflow.mobile.data.remote.dto.TokenResponseDto
import com.turnoflow.mobile.data.remote.dto.TurnoEstadoUpdateRequestDto
import com.turnoflow.mobile.data.remote.dto.TurnoResponseDto
import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.PrioridadTurno
import com.turnoflow.mobile.domain.model.RolUsuario
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DtoDeserializationTest {

    private val gson = Gson()

    @Test
    fun deserializesTokenResponseFromRealBackendJson() {
        val json = """
            {
              "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.payload.sig",
              "token_type": "bearer",
              "expires_in": 3600,
              "usuario": {
                "id": 2,
                "nombre_completo": "Andres Castaneda",
                "documento_identidad": "1022334455",
                "correo": "operario1@turnoflow.co",
                "telefono": "+57 3001112233",
                "rol": "operario",
                "activo": true,
                "creado_en": "2026-12-15T15:30:00Z",
                "actualizado_en": "2026-12-15T15:30:00Z"
              }
            }
        """.trimIndent()

        val dto = gson.fromJson(json, TokenResponseDto::class.java)

        assertEquals("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.payload.sig", dto.accessToken)
        assertEquals("bearer", dto.tokenType)
        assertEquals(3600, dto.expiresIn)
        assertEquals(2, dto.usuario.id)
        assertEquals("Andres Castaneda", dto.usuario.nombreCompleto)
        assertEquals("operario1@turnoflow.co", dto.usuario.correo)
        assertEquals(RolUsuario.OPERARIO, RolUsuario.fromApiValue(dto.usuario.rol))
        assertTrue(dto.usuario.activo)
    }

    @Test
    fun deserializesTurnoResponseAndMapsToDomain() {
        val json = """
            {
              "id": 4,
              "codigo_turno": "ATN-002",
              "usuario_id": 4,
              "servicio_id": 1,
              "operario_id": 2,
              "estado": "pendiente",
              "prioridad": "preferencial",
              "fecha_programada": "2026-12-20T15:00:00Z",
              "llamado_en": null,
              "finalizado_en": null,
              "observaciones": "Consulta de trámite.",
              "creado_en": "2026-12-15T15:42:00Z",
              "actualizado_en": "2026-12-15T15:42:00Z",
              "servicio_codigo": "ATN",
              "servicio_nombre": "Atención General",
              "modulo_atencion": "Módulo 1",
              "cliente_nombre": "Maria Fernanda Gomez",
              "operario_nombre": "Andres Castaneda"
            }
        """.trimIndent()

        val dto = gson.fromJson(json, TurnoResponseDto::class.java)
        val turno = dto.toDomain()

        assertEquals(4, turno.id)
        assertEquals("ATN-002", turno.codigoTurno)
        assertEquals(EstadoTurno.PENDIENTE, turno.estado)
        assertEquals(PrioridadTurno.PREFERENCIAL, turno.prioridad)
        assertEquals("Atención General", turno.servicioNombre)
        assertEquals("Módulo 1", turno.moduloAtencion)
        assertEquals("Maria Fernanda Gomez", turno.clienteNombre)
        assertEquals("Andres Castaneda", turno.operarioNombre)
        assertEquals("Consulta de trámite.", turno.observaciones)
        assertNull(turno.llamadoEn)
        assertNull(turno.finalizadoEn)
    }

    @Test
    fun serializesTurnoEstadoUpdateRequestMatchingBackendSchema() {
        val payload = TurnoEstadoUpdateRequestDto(
            estado = EstadoTurno.ATENDIDO.apiValue,
            observaciones = "Atención finalizada satisfactoriamente.",
        )

        val json = gson.toJson(payload)

        assertTrue(json.contains("\"estado\":\"atendido\""))
        assertTrue(json.contains("\"observaciones\":\"Atención finalizada satisfactoriamente.\""))
    }

    @Test
    fun extractsFastApiErrorDetailsForStringAndValidationArray() {
        val businessError = """{"detail":"Transición de estado no permitida: atendido -> en_atencion."}"""
        val validationError = """{"detail":[{"loc":["body","correo"],"msg":"value is not a valid email address"}]}"""

        assertEquals(
            "Transición de estado no permitida: atendido -> en_atencion.",
            ApiErrorParser.extractDetail(businessError),
        )
        assertEquals(
            "value is not a valid email address",
            ApiErrorParser.extractDetail(validationError),
        )
        assertNull(ApiErrorParser.extractDetail("not json"))
    }
}
