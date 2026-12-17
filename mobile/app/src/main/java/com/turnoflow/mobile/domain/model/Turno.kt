package com.turnoflow.mobile.domain.model

import java.time.LocalDateTime
import java.time.OffsetDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.util.Locale

data class Turno(
    val id: Int,
    val codigoTurno: String,
    val usuarioId: Int,
    val servicioId: Int,
    val operarioId: Int?,
    val estado: EstadoTurno,
    val prioridad: PrioridadTurno,
    val fechaProgramada: String,
    val llamadoEn: String?,
    val finalizadoEn: String?,
    val observaciones: String?,
    val creadoEn: String,
    val actualizadoEn: String,
    val servicioCodigo: String?,
    val servicioNombre: String?,
    val moduloAtencion: String?,
    val clienteNombre: String?,
    val operarioNombre: String?,
) {
    val fechaProgramadaFormatted: String
        get() = formatIsoDateTime(fechaProgramada)

    val llamadoEnFormatted: String?
        get() = llamadoEn?.let(::formatIsoDateTime)

    val finalizadoEnFormatted: String?
        get() = finalizadoEn?.let(::formatIsoDateTime)

    companion object {
        private val displayFormatter: DateTimeFormatter =
            DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm", Locale.forLanguageTag("es-CO"))

        fun formatIsoDateTime(raw: String, zoneId: ZoneId = ZoneId.systemDefault()): String {
            val trimmed = raw.trim()
            if (trimmed.isEmpty()) return raw
            return runCatching {
                OffsetDateTime.parse(trimmed)
                    .atZoneSameInstant(zoneId)
                    .format(displayFormatter)
            }.recoverCatching {
                LocalDateTime.parse(trimmed).format(displayFormatter)
            }.getOrDefault(trimmed)
        }
    }
}
