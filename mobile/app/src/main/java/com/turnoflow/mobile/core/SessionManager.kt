package com.turnoflow.mobile.core

import android.content.Context
import android.content.SharedPreferences
import com.turnoflow.mobile.domain.model.RolUsuario
import com.turnoflow.mobile.domain.model.UserSession

class SessionManager(context: Context) {

    private val prefs: SharedPreferences = context.applicationContext.getSharedPreferences(
        PREFS_NAME,
        Context.MODE_PRIVATE,
    )

    fun saveSession(accessToken: String, user: UserSession) {
        prefs.edit()
            .putString(KEY_ACCESS_TOKEN, accessToken)
            .putInt(KEY_USER_ID, user.id)
            .putString(KEY_USER_NAME, user.nombreCompleto)
            .putString(KEY_USER_EMAIL, user.correo)
            .putString(KEY_USER_ROLE, user.rol.apiValue)
            .apply()
    }

    fun getToken(): String? =
        prefs.getString(KEY_ACCESS_TOKEN, null)?.takeIf { it.isNotBlank() }

    fun getUser(): UserSession? {
        val id = prefs.getInt(KEY_USER_ID, INVALID_ID)
        val name = prefs.getString(KEY_USER_NAME, null)
        val email = prefs.getString(KEY_USER_EMAIL, null)
        val role = RolUsuario.fromApiValue(prefs.getString(KEY_USER_ROLE, null))

        if (id == INVALID_ID || name.isNullOrBlank() || email.isNullOrBlank() || role == null) {
            return null
        }

        return UserSession(
            id = id,
            nombreCompleto = name,
            correo = email,
            rol = role,
        )
    }

    fun isLoggedIn(): Boolean = getToken() != null && getUser() != null

    fun clearSession() {
        prefs.edit().clear().apply()
    }

    companion object {
        private const val PREFS_NAME = "turnoflow_mobile_session"
        private const val KEY_ACCESS_TOKEN = "access_token"
        private const val KEY_USER_ID = "user_id"
        private const val KEY_USER_NAME = "user_name"
        private const val KEY_USER_EMAIL = "user_email"
        private const val KEY_USER_ROLE = "user_role"
        private const val INVALID_ID = -1
    }
}
