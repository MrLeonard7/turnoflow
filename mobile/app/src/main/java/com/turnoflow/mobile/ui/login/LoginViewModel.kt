package com.turnoflow.mobile.ui.login

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.turnoflow.mobile.core.ApiConfig
import com.turnoflow.mobile.data.repository.ApiResult
import com.turnoflow.mobile.data.repository.AuthRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class LoginUiState(
    val correo: String = "",
    val password: String = "",
    val passwordVisible: Boolean = false,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val infoMessage: String? = null,
    val isDemoExpanded: Boolean = false,
    val isLoginSuccessful: Boolean = false,
)

class LoginViewModel(
    private val authRepository: AuthRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    fun onCorreoChange(value: String) {
        _uiState.update { it.copy(correo = value, errorMessage = null) }
    }

    fun onPasswordChange(value: String) {
        _uiState.update { it.copy(password = value, errorMessage = null) }
    }

    fun togglePasswordVisibility() {
        _uiState.update { it.copy(passwordVisible = !it.passwordVisible) }
    }

    fun toggleDemoExpanded() {
        _uiState.update { it.copy(isDemoExpanded = !it.isDemoExpanded) }
    }

    fun fillDemoCredentials() {
        _uiState.update {
            it.copy(
                correo = ApiConfig.DEMO_OPERATOR_EMAIL,
                password = ApiConfig.DEMO_OPERATOR_PASSWORD,
                errorMessage = null,
                infoMessage = "Credenciales de operario demo cargadas.",
            )
        }
    }

    fun setSessionMessage(message: String?) {
        if (!message.isNullOrBlank()) {
            _uiState.update { it.copy(infoMessage = message, errorMessage = null) }
        }
    }

    fun login() {
        val current = _uiState.value
        val email = current.correo.trim()
        val password = current.password

        if (email.isEmpty() || !email.contains("@")) {
            _uiState.update { it.copy(errorMessage = "Ingresa un correo electrónico válido.") }
            return
        }
        if (password.isEmpty()) {
            _uiState.update { it.copy(errorMessage = "Ingresa tu contraseña.") }
            return
        }
        if (current.isLoading) return

        viewModelScope.launch {
            _uiState.update {
                it.copy(
                    isLoading = true,
                    errorMessage = null,
                    infoMessage = null,
                )
            }

            when (val result = authRepository.login(email, password)) {
                is ApiResult.Success -> {
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            errorMessage = null,
                            isLoginSuccessful = true,
                        )
                    }
                }
                is ApiResult.Unauthorized -> {
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            errorMessage = result.message,
                        )
                    }
                }
                is ApiResult.Error -> {
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            errorMessage = result.message,
                        )
                    }
                }
            }
        }
    }

    fun consumeLoginSuccess() {
        _uiState.update { it.copy(isLoginSuccessful = false, password = "") }
    }

    companion object {
        fun provideFactory(authRepository: AuthRepository): ViewModelProvider.Factory =
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T {
                    return LoginViewModel(authRepository) as T
                }
            }
    }
}
