package com.turnoflow.mobile.data.remote.dto

import com.google.gson.annotations.SerializedName

data class UsuarioResponseDto(
    @SerializedName("id") val id: Int,
    @SerializedName("nombre_completo") val nombreCompleto: String,
    @SerializedName("documento_identidad") val documentoIdentidad: String?,
    @SerializedName("correo") val correo: String,
    @SerializedName("telefono") val telefono: String?,
    @SerializedName("rol") val rol: String,
    @SerializedName("activo") val activo: Boolean,
    @SerializedName("creado_en") val creadoEn: String,
    @SerializedName("actualizado_en") val actualizadoEn: String,
)
