package com.turnoflow.mobile.ui.turnos

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.PrioridadTurno
import com.turnoflow.mobile.ui.theme.PriorityNormalBg
import com.turnoflow.mobile.ui.theme.PriorityNormalFg
import com.turnoflow.mobile.ui.theme.PriorityPreferencialBg
import com.turnoflow.mobile.ui.theme.PriorityPreferencialFg
import com.turnoflow.mobile.ui.theme.PriorityUrgenteBg
import com.turnoflow.mobile.ui.theme.PriorityUrgenteFg
import com.turnoflow.mobile.ui.theme.StatusAtendidoBg
import com.turnoflow.mobile.ui.theme.StatusAtendidoFg
import com.turnoflow.mobile.ui.theme.StatusCanceladoBg
import com.turnoflow.mobile.ui.theme.StatusCanceladoFg
import com.turnoflow.mobile.ui.theme.StatusEnAtencionBg
import com.turnoflow.mobile.ui.theme.StatusEnAtencionFg
import com.turnoflow.mobile.ui.theme.StatusNoPresentadoBg
import com.turnoflow.mobile.ui.theme.StatusNoPresentadoFg
import com.turnoflow.mobile.ui.theme.StatusPendienteBg
import com.turnoflow.mobile.ui.theme.StatusPendienteFg

@Composable
fun EstadoTurnoBadge(
    estado: EstadoTurno,
    modifier: Modifier = Modifier,
) {
    val (bg, fg) = estadoColors(estado)
    Surface(
        color = bg,
        shape = MaterialTheme.shapes.small,
        modifier = modifier,
    ) {
        Text(
            text = estado.displayLabel,
            style = MaterialTheme.typography.labelMedium,
            fontWeight = FontWeight.SemiBold,
            color = fg,
            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
        )
    }
}

@Composable
fun PrioridadTurnoBadge(
    prioridad: PrioridadTurno,
    modifier: Modifier = Modifier,
) {
    val (bg, fg) = when (prioridad) {
        PrioridadTurno.URGENTE -> PriorityUrgenteBg to PriorityUrgenteFg
        PrioridadTurno.PREFERENCIAL -> PriorityPreferencialBg to PriorityPreferencialFg
        PrioridadTurno.NORMAL -> PriorityNormalBg to PriorityNormalFg
    }
    Surface(
        color = bg,
        shape = MaterialTheme.shapes.small,
        modifier = modifier,
    ) {
        Text(
            text = prioridad.displayLabel,
            style = MaterialTheme.typography.labelMedium,
            fontWeight = FontWeight.Medium,
            color = fg,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
        )
    }
}

private fun estadoColors(estado: EstadoTurno): Pair<Color, Color> = when (estado) {
    EstadoTurno.PENDIENTE -> StatusPendienteBg to StatusPendienteFg
    EstadoTurno.EN_ATENCION -> StatusEnAtencionBg to StatusEnAtencionFg
    EstadoTurno.ATENDIDO -> StatusAtendidoBg to StatusAtendidoFg
    EstadoTurno.CANCELADO -> StatusCanceladoBg to StatusCanceladoFg
    EstadoTurno.NO_PRESENTADO -> StatusNoPresentadoBg to StatusNoPresentadoFg
}
