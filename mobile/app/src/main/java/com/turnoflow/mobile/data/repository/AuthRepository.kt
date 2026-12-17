package com.turnoflow.mobile.data.repository

import com.turnoflow.mobile.core.SessionManager
import com.turnoflow.mobile.data.remote.ApiErrorParser
import com.turnoflow.mobile.data.remote.TurnoFlowApi
import com.turnoflow.mobile.data.remote.dto.LoginRequestDto
import com.turnoflow.mobile.domain.model.RolUsuario
import com.turnoflow.mobile.domain.model.UserSession
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException

class AuthRepository(
    private val api: TurnoFlowApi,
    private val sessionManager: SessionManager,
) {

    fun getActiveSession(): UserSession? = sessionManager.getUser()

    fun isLoggedIn(): Boolean = sessionManager.isLoggedIn()

    fun logout() {
        sessionManager.clearSession()
    }

    suspend fun login(correo: String, password: String): ApiResult<UserSession> =
        withContext(Dispatchers.IO) {
            try {
                val response = api.login(
                    LoginRequestDto(
                        correo = correo.trim(),
                        password = password,
                    ),
                )

                if (response.isSuccessful) {
                    val body = response.body()
                        ?: return@withContext ApiResult.Error("Respuesta vacía del servidor.")

                    val role = RolUsuario.fromApiValue(body.usuario.rol)
                    if (role == null || !role.isAllowedInMobileApp()) {
                        sessionManager.clearSession()
                        return@withContext ApiResult.Error(
                            "Esta aplicación móvil es exclusiva para atención en piso (operarios). " +
                                "Los usuarios con rol cliente deben usar el portal web.",
                        )
                    }

                    val session = UserSession(
                        id = body.usuario.id,
                        nombreCompleto = body.usuario.nombreCompleto,
                        correo = body.usuario.correo,
                        rol = role,
                    )
                    sessionManager.saveSession(body.accessToken, session)
                    ApiResult.Success(session)
                } else {
                    val detail = ApiErrorParser.extractDetail(response.errorBody()?.string())
                    val fallback = when (response.code()) {
                        400 -> "Solicitud inválida. Verifica los datos ingresados."
                        401 -> "Correo o contraseña incorrectos."
                        403 -> "Tu cuenta no tiene permisos para iniciar sesión."
                        409 -> "Conflicto al procesar la solicitud."
                        422 -> "Formato de correo o contraseña inválido."
                        in 500..599 -> "El servidor presentó un error temporal. Intenta nuevamente."
                        else -> "No fue posible iniciar sesión (HTTP ${response.code()})."
                    }
                    ApiResult.Error(detail ?: fallback, response.code())
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: SocketTimeoutException) {
                ApiResult.Error(
                    "El servidor tardó demasiado en responder (posible inicio en frío). Intenta nuevamente.",
                )
            } catch (_: UnknownHostException) {
                ApiResult.Error(
                    "No se pudo conectar con el servidor. Verifica tu conexión a internet.",
                )
            } catch (_: IOException) {
                ApiResult.Error(
                    "Error de red al comunicarse con el servidor. Intenta nuevamente.",
                )
            } catch (_: Exception) {
                ApiResult.Error("Ocurrió un error inesperado al iniciar sesión.")
            }
        }
}
