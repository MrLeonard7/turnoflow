package com.turnoflow.mobile.data.remote

import com.turnoflow.mobile.data.remote.dto.LoginRequestDto
import com.turnoflow.mobile.data.remote.dto.TokenResponseDto
import com.turnoflow.mobile.data.remote.dto.TurnoEstadoUpdateRequestDto
import com.turnoflow.mobile.data.remote.dto.TurnoResponseDto
import com.turnoflow.mobile.data.remote.dto.UsuarioResponseDto
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.PATCH
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

interface TurnoFlowApi {

    @POST("api/v1/auth/login")
    suspend fun login(
        @Body request: LoginRequestDto,
    ): Response<TokenResponseDto>

    @GET("api/v1/auth/me")
    suspend fun getMe(): Response<UsuarioResponseDto>

    @GET("api/v1/turnos")
    suspend fun getTurnos(
        @Query("servicio_id") servicioId: Int? = null,
        @Query("estado") estado: String? = null,
    ): Response<List<TurnoResponseDto>>

    @GET("api/v1/turnos/{turno_id}")
    suspend fun getTurnoById(
        @Path("turno_id") turnoId: Int,
    ): Response<TurnoResponseDto>

    @PATCH("api/v1/turnos/{turno_id}/estado")
    suspend fun updateTurnoEstado(
        @Path("turno_id") turnoId: Int,
        @Body request: TurnoEstadoUpdateRequestDto,
    ): Response<TurnoResponseDto>
}
