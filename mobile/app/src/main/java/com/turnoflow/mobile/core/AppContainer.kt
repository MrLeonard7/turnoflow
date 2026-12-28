package com.turnoflow.mobile.core

import android.content.Context
import android.content.pm.ApplicationInfo
import com.google.gson.Gson
import com.google.gson.GsonBuilder
import com.turnoflow.mobile.data.remote.AuthInterceptor
import com.turnoflow.mobile.data.remote.TurnoFlowApi
import com.turnoflow.mobile.data.repository.AuthRepository
import com.turnoflow.mobile.data.repository.TurnoRepository
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

class AppContainer(context: Context) {

    private val appContext: Context = context.applicationContext

    private val isDebuggable: Boolean =
        (appContext.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE) != 0

    private val _sessionExpiredEvents = MutableSharedFlow<String>(extraBufferCapacity = 1)
    val sessionExpiredEvents: SharedFlow<String> = _sessionExpiredEvents.asSharedFlow()

    val sessionManager: SessionManager by lazy {
        SessionManager(appContext)
    }

    val gson: Gson by lazy {
        GsonBuilder().create()
    }

    private val okHttpClient: OkHttpClient by lazy {
        val loggingInterceptor = HttpLoggingInterceptor().apply {
            level = if (isDebuggable) {
                HttpLoggingInterceptor.Level.BODY
            } else {
                HttpLoggingInterceptor.Level.NONE
            }
        }

        OkHttpClient.Builder()
            .connectTimeout(ApiConfig.TIMEOUT_SECONDS, TimeUnit.SECONDS)
            .readTimeout(ApiConfig.TIMEOUT_SECONDS, TimeUnit.SECONDS)
            .writeTimeout(ApiConfig.TIMEOUT_SECONDS, TimeUnit.SECONDS)
            .addInterceptor(AuthInterceptor(sessionManager))
            .addInterceptor(loggingInterceptor)
            .build()
    }

    private val retrofit: Retrofit by lazy {
        Retrofit.Builder()
            .baseUrl(ApiConfig.DEFAULT_BASE_URL)
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create(gson))
            .build()
    }

    val api: TurnoFlowApi by lazy {
        retrofit.create(TurnoFlowApi::class.java)
    }

    val authRepository: AuthRepository by lazy {
        AuthRepository(
            api = api,
            sessionManager = sessionManager,
        )
    }

    val turnoRepository: TurnoRepository by lazy {
        TurnoRepository(
            api = api,
            sessionManager = sessionManager,
            onSessionExpired = {
                _sessionExpiredEvents.tryEmit(
                    "Tu sesión ha expirado. Inicia sesión nuevamente.",
                )
            },
        )
    }
}
