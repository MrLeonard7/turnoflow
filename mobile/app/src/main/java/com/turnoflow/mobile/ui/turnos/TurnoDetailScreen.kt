package com.turnoflow.mobile.ui.turnos

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Cancel
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.PersonOff
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.TaskAlt
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.turnoflow.mobile.core.ApiConfig
import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.Turno

private const val MAX_OBSERVACION_LENGTH = 500

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TurnoDetailScreen(
    turnoId: Int,
    viewModel: TurnosViewModel,
    onNavigateBack: () -> Unit,
) {
    val uiState by viewModel.uiState.collectAsState()
    val turno = uiState.selectedTurno

    var observacionText by remember(turnoId) { mutableStateOf("") }
    var initializedFromTurno by remember(turnoId) { mutableStateOf(false) }
    var pendingTargetEstado by remember { mutableStateOf<EstadoTurno?>(null) }

    LaunchedEffect(turnoId) {
        viewModel.loadTurnoDetail(turnoId)
    }

    LaunchedEffect(turno?.id, turno?.observaciones) {
        if (turno != null && !initializedFromTurno) {
            observacionText = turno.observaciones.orEmpty()
            initializedFromTurno = true
        }
    }

    LaunchedEffect(uiState.shouldNavigateBackFromDetail) {
        if (uiState.shouldNavigateBackFromDetail) {
            viewModel.consumeNavigateBackFromDetail()
            onNavigateBack()
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = turno?.let { "Turno ${it.codigoTurno}" } ?: "Detalle del turno",
                        style = MaterialTheme.typography.titleLarge,
                    )
                },
                navigationIcon = {
                    IconButton(
                        onClick = onNavigateBack,
                        enabled = !uiState.isUpdatingEstado,
                    ) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                            contentDescription = "Volver",
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                    titleContentColor = MaterialTheme.colorScheme.onPrimaryContainer,
                    navigationIconContentColor = MaterialTheme.colorScheme.onPrimaryContainer,
                ),
            )
        },
    ) { innerPadding ->
        when {
            uiState.isLoadingDetail && turno == null -> {
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(innerPadding)
                        .padding(32.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        CircularProgressIndicator()
                        Text(
                            text = ApiConfig.CONNECTING_MESSAGE,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            textAlign = TextAlign.Center,
                        )
                    }
                }
            }
            turno == null -> {
                Box(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(innerPadding)
                        .padding(32.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Column(
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        Icon(
                            imageVector = Icons.Filled.Warning,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.error,
                            modifier = Modifier.size(44.dp),
                        )
                        Text(
                            text = uiState.detailErrorMessage ?: "No se encontró el turno.",
                            style = MaterialTheme.typography.bodyLarge,
                            textAlign = TextAlign.Center,
                        )
                        Button(onClick = { viewModel.loadTurnoDetail(turnoId) }) {
                            Text("Reintentar")
                        }
                    }
                }
            }
            else -> {
                TurnoDetailContent(
                    turno = turno,
                    observacionText = observacionText,
                    onObservacionChange = { newValue ->
                        if (newValue.length <= MAX_OBSERVACION_LENGTH) {
                            observacionText = newValue
                        }
                    },
                    isUpdating = uiState.isUpdatingEstado,
                    errorMessage = uiState.detailErrorMessage,
                    onRequestTransition = { targetEstado ->
                        pendingTargetEstado = targetEstado
                    },
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(innerPadding),
                )
            }
        }
    }

    val confirmEstado = pendingTargetEstado
    if (confirmEstado != null && turno != null) {
        AlertDialog(
            onDismissRequest = { pendingTargetEstado = null },
            title = { Text("Confirmar cambio de estado") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(
                        text = "¿Deseas cambiar el turno ${turno.codigoTurno} a \"${confirmEstado.displayLabel}\"?",
                    )
                    val trimmedObs = observacionText.trim()
                    if (trimmedObs.isNotEmpty()) {
                        Text(
                            text = "Observación: $trimmedObs",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        pendingTargetEstado = null
                        viewModel.updateTurnoEstado(
                            turnoId = turno.id,
                            targetEstado = confirmEstado,
                            observaciones = observacionText,
                        )
                    },
                ) {
                    Text("Confirmar")
                }
            },
            dismissButton = {
                TextButton(onClick = { pendingTargetEstado = null }) {
                    Text("Cancelar")
                }
            },
        )
    }
}

@Composable
private fun TurnoDetailContent(
    turno: Turno,
    observacionText: String,
    onObservacionChange: (String) -> Unit,
    isUpdating: Boolean,
    errorMessage: String?,
    onRequestTransition: (EstadoTurno) -> Unit,
    modifier: Modifier = Modifier,
) {
    val allowedTransitions = turno.estado.allowedTransitions()

    Column(
        modifier = modifier
            .imePadding()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        // Enriched Turno Summary Card
        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
            elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = turno.codigoTurno,
                        style = MaterialTheme.typography.headlineSmall,
                        color = MaterialTheme.colorScheme.primary,
                    )
                    EstadoTurnoBadge(estado = turno.estado)
                }

                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    PrioridadTurnoBadge(prioridad = turno.prioridad)
                    if (!turno.moduloAtencion.isNullOrBlank()) {
                        Text(
                            text = turno.moduloAtencion,
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.align(Alignment.CenterVertically),
                        )
                    }
                }

                HorizontalDivider()

                DetailRow(
                    label = "Cliente",
                    value = turno.clienteNombre ?: "Cliente #${turno.usuarioId}",
                )
                DetailRow(
                    label = "Servicio",
                    value = buildString {
                        append(turno.servicioNombre ?: "Servicio #${turno.servicioId}")
                        if (!turno.servicioCodigo.isNullOrBlank()) {
                            append(" (${turno.servicioCodigo})")
                        }
                    },
                )
                DetailRow(
                    label = "Operario",
                    value = turno.operarioNombre ?: "Sin asignar",
                )
                DetailRow(
                    label = "Fecha programada",
                    value = turno.fechaProgramadaFormatted,
                )
                turno.llamadoEnFormatted?.let {
                    DetailRow(label = "Llamado en", value = it)
                }
                turno.finalizadoEnFormatted?.let {
                    DetailRow(label = "Finalizado en", value = it)
                }
                DetailRow(
                    label = "Observación previa",
                    value = turno.observaciones?.takeIf { it.isNotBlank() } ?: "Sin observaciones",
                )
            }
        }

        // Observation editor card
        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
            elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Text(
                    text = "Observación de atención",
                    style = MaterialTheme.typography.titleMedium,
                )
                OutlinedTextField(
                    value = observacionText,
                    onValueChange = onObservacionChange,
                    label = { Text("Observación") },
                    placeholder = { Text("Agrega o actualiza una nota para el historial del turno...") },
                    enabled = !turno.estado.isTerminal && !isUpdating,
                    minLines = 3,
                    maxLines = 5,
                    supportingText = {
                        Text("${observacionText.length}/$MAX_OBSERVACION_LENGTH")
                    },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        }

        // Error feedback
        errorMessage?.let { error ->
            Card(
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.errorContainer,
                ),
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    modifier = Modifier.padding(12.dp),
                    verticalAlignment = Alignment.Top,
                ) {
                    Icon(
                        imageVector = Icons.Filled.Warning,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onErrorContainer,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = error,
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onErrorContainer,
                    )
                }
            }
        }

        // Loading notice during state transition
        if (isUpdating) {
            Card(
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                ),
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    modifier = Modifier.padding(14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(20.dp),
                        strokeWidth = 2.dp,
                    )
                    Spacer(modifier = Modifier.width(12.dp))
                    Text(
                        text = ApiConfig.CONNECTING_MESSAGE,
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onPrimaryContainer,
                    )
                }
            }
        }

        // State transitions or terminal indicator
        if (turno.estado.isTerminal || allowedTransitions.isEmpty()) {
            Card(
                colors = CardDefaults.cardColors(
                    containerColor = MaterialTheme.colorScheme.surfaceVariant,
                ),
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    modifier = Modifier.padding(16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(
                        imageVector = Icons.Filled.TaskAlt,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Spacer(modifier = Modifier.width(12.dp))
                    Column {
                        Text(
                            text = "Turno finalizado",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.SemiBold,
                        )
                        Text(
                            text = "Estado actual: ${turno.estado.displayLabel}. No se permiten nuevas transiciones.",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        } else {
            Text(
                text = "Acciones disponibles",
                style = MaterialTheme.typography.titleMedium,
            )

            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                allowedTransitions.forEach { targetEstado ->
                    TransitionActionButton(
                        targetEstado = targetEstado,
                        enabled = !isUpdating,
                        onClick = { onRequestTransition(targetEstado) },
                    )
                }
            }
        }

        Spacer(modifier = Modifier.height(16.dp))
    }
}

@Composable
private fun TransitionActionButton(
    targetEstado: EstadoTurno,
    enabled: Boolean,
    onClick: () -> Unit,
) {
    val icon: ImageVector = when (targetEstado) {
        EstadoTurno.EN_ATENCION -> Icons.Filled.PlayArrow
        EstadoTurno.ATENDIDO -> Icons.Filled.CheckCircle
        EstadoTurno.CANCELADO -> Icons.Filled.Cancel
        EstadoTurno.NO_PRESENTADO -> Icons.Filled.PersonOff
        EstadoTurno.PENDIENTE -> Icons.Filled.PlayArrow
    }

    val isPrimaryAction = targetEstado == EstadoTurno.EN_ATENCION ||
        targetEstado == EstadoTurno.ATENDIDO

    if (isPrimaryAction) {
        Button(
            onClick = onClick,
            enabled = enabled,
            modifier = Modifier
                .fillMaxWidth()
                .height(48.dp),
        ) {
            Icon(imageVector = icon, contentDescription = null, modifier = Modifier.size(20.dp))
            Spacer(modifier = Modifier.width(8.dp))
            Text(text = targetEstado.actionLabel, fontWeight = FontWeight.SemiBold)
        }
    } else {
        val isDestructive = targetEstado == EstadoTurno.CANCELADO
        OutlinedButton(
            onClick = onClick,
            enabled = enabled,
            colors = if (isDestructive) {
                ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error)
            } else {
                ButtonDefaults.outlinedButtonColors()
            },
            modifier = Modifier
                .fillMaxWidth()
                .height(48.dp),
        ) {
            Icon(imageVector = icon, contentDescription = null, modifier = Modifier.size(20.dp))
            Spacer(modifier = Modifier.width(8.dp))
            Text(text = targetEstado.actionLabel)
        }
    }
}

@Composable
private fun DetailRow(
    label: String,
    value: String,
) {
    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
        Text(
            text = label,
            style = MaterialTheme.typography.labelMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Text(
            text = value,
            style = MaterialTheme.typography.bodyLarge,
            fontWeight = FontWeight.Medium,
        )
    }
}
