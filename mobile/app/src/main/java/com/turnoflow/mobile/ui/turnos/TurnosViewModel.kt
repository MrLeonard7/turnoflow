package com.turnoflow.mobile.ui.turnos

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.turnoflow.mobile.data.repository.ApiResult
import com.turnoflow.mobile.data.repository.AuthRepository
import com.turnoflow.mobile.data.repository.TurnoRepository
import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.Turno
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class TurnoFilter(
    val label: String,
    val estado: EstadoTurno?,
) {
    TODOS("Todos", null),
    PENDIENTES(EstadoTurno.PENDIENTE.filterLabel, EstadoTurno.PENDIENTE),
    EN_ATENCION(EstadoTurno.EN_ATENCION.filterLabel, EstadoTurno.EN_ATENCION),
    ATENDIDOS(EstadoTurno.ATENDIDO.filterLabel, EstadoTurno.ATENDIDO),
    CANCELADOS(EstadoTurno.CANCELADO.filterLabel, EstadoTurno.CANCELADO),
    NO_PRESENTADOS(EstadoTurno.NO_PRESENTADO.filterLabel, EstadoTurno.NO_PRESENTADO),
}

data class TurnosUiState(
    val operatorName: String = "",
    val operatorRoleLabel: String = "",
    val allTurnos: List<Turno> = emptyList(),
    val selectedFilter: TurnoFilter = TurnoFilter.TODOS,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val selectedTurno: Turno? = null,
    val isLoadingDetail: Boolean = false,
    val isUpdatingEstado: Boolean = false,
    val detailErrorMessage: String? = null,
    val snackbarMessage: String? = null,
    val shouldNavigateBackFromDetail: Boolean = false,
) {
    val filteredTurnos: List<Turno>
        get() = when (val estado = selectedFilter.estado) {
            null -> allTurnos
            else -> allTurnos.filter { it.estado == estado }
        }

    fun countFor(filter: TurnoFilter): Int = when (val estado = filter.estado) {
        null -> allTurnos.size
        else -> allTurnos.count { it.estado == estado }
    }
}

class TurnosViewModel(
    private val authRepository: AuthRepository,
    private val turnoRepository: TurnoRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(TurnosUiState())
    val uiState: StateFlow<TurnosUiState> = _uiState.asStateFlow()

    init {
        refreshSessionInfo()
    }

    fun refreshSessionInfo() {
        val user = authRepository.getActiveSession()
        _uiState.update {
            it.copy(
                operatorName = user?.nombreCompleto.orEmpty(),
                operatorRoleLabel = user?.rol?.displayLabel.orEmpty(),
            )
        }
    }

    fun loadTurnos() {
        refreshSessionInfo()
        if (_uiState.value.isLoading) return

        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }

            when (val result = turnoRepository.getTurnos()) {
                is ApiResult.Success -> {
                    _uiState.update { state ->
                        val refreshedSelected = state.selectedTurno?.let { current ->
                            result.data.firstOrNull { it.id == current.id } ?: current
                        }
                        state.copy(
                            allTurnos = result.data,
                            selectedTurno = refreshedSelected,
                            isLoading = false,
                            errorMessage = null,
                        )
                    }
                }
                is ApiResult.Unauthorized -> {
                    _uiState.update { it.copy(isLoading = false) }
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

    fun selectFilter(filter: TurnoFilter) {
        _uiState.update { it.copy(selectedFilter = filter) }
    }

    fun loadTurnoDetail(turnoId: Int) {
        val cached = _uiState.value.allTurnos.firstOrNull { it.id == turnoId }
        _uiState.update {
            it.copy(
                selectedTurno = cached,
                isLoadingDetail = cached == null,
                detailErrorMessage = null,
                shouldNavigateBackFromDetail = false,
            )
        }

        viewModelScope.launch {
            when (val result = turnoRepository.getTurnoById(turnoId)) {
                is ApiResult.Success -> {
                    _uiState.update { state ->
                        val updatedList = if (state.allTurnos.any { it.id == result.data.id }) {
                            state.allTurnos.map { if (it.id == result.data.id) result.data else it }
                        } else {
                            state.allTurnos
                        }
                        state.copy(
                            selectedTurno = result.data,
                            allTurnos = updatedList,
                            isLoadingDetail = false,
                            detailErrorMessage = null,
                        )
                    }
                }
                is ApiResult.Unauthorized -> {
                    _uiState.update { it.copy(isLoadingDetail = false) }
                }
                is ApiResult.Error -> {
                    _uiState.update { state ->
                        state.copy(
                            isLoadingDetail = false,
                            detailErrorMessage = if (state.selectedTurno == null) result.message else null,
                        )
                    }
                }
            }
        }
    }

    fun updateTurnoEstado(
        turnoId: Int,
        targetEstado: EstadoTurno,
        observaciones: String?,
    ) {
        val currentTurno = _uiState.value.selectedTurno
        if (currentTurno != null && !currentTurno.estado.canTransitionTo(targetEstado)) {
            _uiState.update {
                it.copy(
                    detailErrorMessage = "Transición no permitida: ${currentTurno.estado.displayLabel} -> ${targetEstado.displayLabel}.",
                )
            }
            return
        }
        if (_uiState.value.isUpdatingEstado) return

        viewModelScope.launch {
            _uiState.update {
                it.copy(
                    isUpdatingEstado = true,
                    detailErrorMessage = null,
                )
            }

            when (
                val result = turnoRepository.updateTurnoEstado(
                    turnoId = turnoId,
                    nuevoEstado = targetEstado,
                    observaciones = observaciones,
                )
            ) {
                is ApiResult.Success -> {
                    val updated = result.data
                    _uiState.update { state ->
                        val updatedList = state.allTurnos.map {
                            if (it.id == updated.id) updated else it
                        }
                        state.copy(
                            selectedTurno = updated,
                            allTurnos = updatedList,
                            isUpdatingEstado = false,
                            detailErrorMessage = null,
                            snackbarMessage = "Turno ${updated.codigoTurno} actualizado a ${updated.estado.displayLabel}.",
                            shouldNavigateBackFromDetail = true,
                        )
                    }
                    loadTurnos()
                }
                is ApiResult.Unauthorized -> {
                    _uiState.update { it.copy(isUpdatingEstado = false) }
                }
                is ApiResult.Error -> {
                    _uiState.update {
                        it.copy(
                            isUpdatingEstado = false,
                            detailErrorMessage = result.message,
                        )
                    }
                }
            }
        }
    }

    fun consumeNavigateBackFromDetail() {
        _uiState.update { it.copy(shouldNavigateBackFromDetail = false) }
    }

    fun consumeSnackbar() {
        _uiState.update { it.copy(snackbarMessage = null) }
    }

    fun logout() {
        authRepository.logout()
        _uiState.value = TurnosUiState()
    }

    companion object {
        fun provideFactory(
            authRepository: AuthRepository,
            turnoRepository: TurnoRepository,
        ): ViewModelProvider.Factory = object : ViewModelProvider.Factory {
            @Suppress("UNCHECKED_CAST")
            override fun <T : ViewModel> create(modelClass: Class<T>): T {
                return TurnosViewModel(authRepository, turnoRepository) as T
            }
        }
    }
}
