package com.turnoflow.mobile.domain.model

data class UserSession(
    val id: Int,
    val nombreCompleto: String,
    val correo: String,
    val rol: RolUsuario,
)
