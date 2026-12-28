package com.turnoflow.mobile.domain.model

enum class EstadoTurno(
    val apiValue: String,
    val displayLabel: String,
    val filterLabel: String,
    val actionLabel: String,
) {
    PENDIENTE(
        apiValue = "pendiente",
        displayLabel = "Pendiente",
        filterLabel = "Pendientes",
        actionLabel = "Marcar pendiente",
    ),
    EN_ATENCION(
        apiValue = "en_atencion",
        displayLabel = "En atención",
        filterLabel = "En atención",
        actionLabel = "Iniciar atención",
    ),
    ATENDIDO(
        apiValue = "atendido",
        displayLabel = "Atendido",
        filterLabel = "Atendidos",
        actionLabel = "Marcar como atendido",
    ),
    CANCELADO(
        apiValue = "cancelado",
        displayLabel = "Cancelado",
        filterLabel = "Cancelados",
        actionLabel = "Cancelar turno",
    ),
    NO_PRESENTADO(
        apiValue = "no_presentado",
        displayLabel = "No presentado",
        filterLabel = "No presentados",
        actionLabel = "Marcar no presentado",
    );

    val isTerminal: Boolean
        get() = this in TERMINAL_STATES

    fun allowedTransitions(): List<EstadoTurno> =
        ALLOWED_TRANSITIONS[this].orEmpty()

    fun canTransitionTo(target: EstadoTurno): Boolean =
        target in allowedTransitions()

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
}
