package com.turnoflow.mobile

import com.turnoflow.mobile.domain.model.EstadoTurno
import com.turnoflow.mobile.domain.model.RolUsuario
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class TurnoStateTransitionsTest {

    @Test
    fun pendienteAllowsOnlyBackendDefinedTransitions() {
        assertEquals(
            listOf(EstadoTurno.EN_ATENCION, EstadoTurno.CANCELADO, EstadoTurno.NO_PRESENTADO),
            EstadoTurno.PENDIENTE.allowedTransitions(),
        )
        assertTrue(EstadoTurno.PENDIENTE.canTransitionTo(EstadoTurno.EN_ATENCION))
        assertTrue(EstadoTurno.PENDIENTE.canTransitionTo(EstadoTurno.CANCELADO))
        assertTrue(EstadoTurno.PENDIENTE.canTransitionTo(EstadoTurno.NO_PRESENTADO))
        assertFalse(EstadoTurno.PENDIENTE.canTransitionTo(EstadoTurno.ATENDIDO))
        assertFalse(EstadoTurno.PENDIENTE.canTransitionTo(EstadoTurno.PENDIENTE))
        assertFalse(EstadoTurno.PENDIENTE.isTerminal)
    }

    @Test
    fun enAtencionAllowsOnlyBackendDefinedTransitions() {
        assertEquals(
            listOf(EstadoTurno.ATENDIDO, EstadoTurno.CANCELADO, EstadoTurno.NO_PRESENTADO),
            EstadoTurno.EN_ATENCION.allowedTransitions(),
        )
        assertTrue(EstadoTurno.EN_ATENCION.canTransitionTo(EstadoTurno.ATENDIDO))
        assertTrue(EstadoTurno.EN_ATENCION.canTransitionTo(EstadoTurno.CANCELADO))
        assertTrue(EstadoTurno.EN_ATENCION.canTransitionTo(EstadoTurno.NO_PRESENTADO))
        assertFalse(EstadoTurno.EN_ATENCION.canTransitionTo(EstadoTurno.PENDIENTE))
        assertFalse(EstadoTurno.EN_ATENCION.isTerminal)
    }

    @Test
    fun terminalStatesAllowNoTransitions() {
        val terminals = listOf(
            EstadoTurno.ATENDIDO,
            EstadoTurno.CANCELADO,
            EstadoTurno.NO_PRESENTADO,
        )

        terminals.forEach { state ->
            assertTrue("$state should be terminal", state.isTerminal)
            assertTrue("$state should have no transitions", state.allowedTransitions().isEmpty())
            EstadoTurno.entries.forEach { target ->
                assertFalse("$state must not transition to $target", state.canTransitionTo(target))
            }
        }
    }

    @Test
    fun mobileAppAllowsOnlyOperarioAndAdminRoles() {
        assertTrue(RolUsuario.OPERARIO.isAllowedInMobileApp())
        assertTrue(RolUsuario.ADMIN.isAllowedInMobileApp())
        assertFalse(RolUsuario.CLIENTE.isAllowedInMobileApp())
    }
}
