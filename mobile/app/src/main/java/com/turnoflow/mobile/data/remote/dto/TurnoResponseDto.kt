package com.turnoflow.mobile.data.remote.dto

import com.google.gson.annotations.SerializedName
import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.PrioridadTurno
import com.turnoflow.mobile.domain.model.Turno

data class TurnoResponseDto(
    @SerializedName("id") val id: Int,
    @SerializedName("codigo_turno") val codigoTurno: String,
    @SerializedName("usuario_id") val usuarioId: Int,
    @SerializedName("servicio_id") val servicioId: Int,
    @SerializedName("operario_id") val operarioId: Int?,
    @SerializedName("estado") val estado: String,
    @SerializedName("prioridad") val prioridad: String,
    @SerializedName("fecha_programada") val fechaProgramada: String,
    @SerializedName("llamado_en") val llamadoEn: String?,
    @SerializedName("finalizado_en") val finalizadoEn: String?,
    @SerializedName("observaciones") val observaciones: String?,
    @SerializedName("creado_en") val creadoEn: String,
    @SerializedName("actualizado_en") val actualizadoEn: String,
    @SerializedName("servicio_codigo") val servicioCodigo: String?,
    @SerializedName("servicio_nombre") val servicioNombre: String?,
    @SerializedName("modulo_atencion") val moduloAtencion: String?,
    @SerializedName("cliente_nombre") val clienteNombre: String?,
    @SerializedName("operario_nombre") val operarioNombre: String?,
) {
    fun toDomain(): Turno = Turno(
        id = id,
        codigoTurno = codigoTurno,
        usuarioId = usuarioId,
        servicioId = servicioId,
        operarioId = operarioId,
        estado = EstadoTurno.fromApiValue(estado) ?: EstadoTurno.PENDIENTE,
        prioridad = PrioridadTurno.fromApiValue(prioridad),
        fechaProgramada = fechaProgramada,
        llamadoEn = llamadoEn,
        finalizadoEn = finalizadoEn,
        observaciones = observaciones,
        creadoEn = creadoEn,
        actualizadoEn = actualizadoEn,
        servicioCodigo = servicioCodigo,
        servicioNombre = servicioNombre,
        moduloAtencion = moduloAtencion,
        clienteNombre = clienteNombre,
        operarioNombre = operarioNombre,
    )
}
