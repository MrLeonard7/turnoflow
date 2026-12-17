package com.turnoflow.mobile.domain.model

enum class PrioridadTurno(
    val apiValue: String,
    val displayLabel: String,
) {
    NORMAL("normal", "Normal"),
    PREFERENCIAL("preferencial", "Preferencial"),
    URGENTE("urgente", "Urgente");

    companion object {
        fun fromApiValue(value: String?): PrioridadTurno =
            entries.firstOrNull { it.apiValue.equals(value?.trim(), ignoreCase = true) } ?: NORMAL
    }
}
