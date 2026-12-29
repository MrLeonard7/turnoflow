package com.turnoflow.mobile.data.remote.dto

import com.google.gson.annotations.SerializedName

data class TurnoEstadoUpdateRequestDto(
    @SerializedName("estado") val estado: String,
    @SerializedName("observaciones") val observaciones: String? = null,
)
