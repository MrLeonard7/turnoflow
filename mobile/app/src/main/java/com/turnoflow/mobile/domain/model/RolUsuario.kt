package com.turnoflow.mobile.domain.model

enum class RolUsuario(
    val apiValue: String,
    val displayLabel: String,
) {
    CLIENTE("cliente", "Cliente"),
    OPERARIO("operario", "Operario"),
    ADMIN("admin", "Administrador");

    fun isAllowedInMobileApp(): Boolean = this == OPERARIO || this == ADMIN

    companion object {
        fun fromApiValue(value: String?): RolUsuario? =
            entries.firstOrNull { it.apiValue.equals(value?.trim(), ignoreCase = true) }
    }
}
