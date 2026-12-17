package com.turnoflow.mobile.data.repository

import com.turnoflow.mobile.core.SessionManager
import com.turnoflow.mobile.data.remote.ApiErrorParser
import com.turnoflow.mobile.data.remote.TurnoFlowApi
import com.turnoflow.mobile.data.remote.dto.TurnoEstadoUpdateRequestDto
import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.Turno
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import retrofit2.Response
import java.io.IOException
import java.net.SocketTimeoutException
import java.net.UnknownHostException

class TurnoRepository(
    private val api: TurnoFlowApi,
    private val sessionManager: SessionManager,
    private val onSessionExpired: () -> Unit,
) {

    suspend fun getTurnos(
        servicioId: Int? = null,
        estado: EstadoTurno? = null,
    ): ApiResult<List<Turno>> = executeAuthorizedRequest(
        call = { api.getTurnos(servicioId = servicioId, estado = estado?.apiValue) },
        mapper = { dtos -> dtos.map { it.toDomain() } },
    )

    suspend fun getTurnoById(turnoId: Int): ApiResult<Turno> = executeAuthorizedRequest(
        call = { api.getTurnoById(turnoId) },
        mapper = { dto -> dto.toDomain() },
    )

    suspend fun updateTurnoEstado(
        turnoId: Int,
        nuevoEstado: EstadoTurno,
        observaciones: String?,
    ): ApiResult<Turno> = executeAuthorizedRequest(
        call = {
            api.updateTurnoEstado(
                turnoId = turnoId,
                request = TurnoEstadoUpdateRequestDto(
                    estado = nuevoEstado.apiValue,
                    observaciones = observaciones?.trim()?.ifBlank { null },
                ),
            )
        },
        mapper = { dto -> dto.toDomain() },
    )

    private suspend fun <Dto, Domain> executeAuthorizedRequest(
        call: suspend () -> Response<Dto>,
        mapper: (Dto) -> Domain,
    ): ApiResult<Domain> = withContext(Dispatchers.IO) {
        try {
            val response = call()
            if (response.isSuccessful) {
                val body = response.body()
                    ?: return@withContext ApiResult.Error("Respuesta vacía del servidor.")
                return@withContext ApiResult.Success(mapper(body))
            }

            val code = response.code()
            val detail = ApiErrorParser.extractDetail(response.errorBody()?.string())

            if (code == 401) {
                sessionManager.clearSession()
                onSessionExpired()
                return@withContext ApiResult.Unauthorized(
                    detail ?: "Tu sesión ha expirado. Inicia sesión nuevamente.",
                )
            }

            val fallback = when (code) {
                400 -> "Operación no permitida por las reglas de negocio del turno."
                403 -> "No tienes permisos para realizar esta acción."
                404 -> "El turno solicitado no fue encontrado."
                409 -> "Conflicto al actualizar el turno. Recarga la lista e intenta nuevamente."
                422 -> "Los datos enviados no son válidos."
                in 500..599 -> "El servidor presentó un error temporal. Intenta nuevamente."
                else -> "Error del servidor (HTTP $code)."
            }
            ApiResult.Error(detail ?: fallback, code)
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
            ApiResult.Error("Ocurrió un error inesperado al consultar los turnos.")
        }
    }
}
