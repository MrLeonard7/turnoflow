package com.turnoflow.mobile.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val DarkColorScheme = darkColorScheme(
    primary = TurnoPrimaryDark,
    onPrimary = TurnoOnPrimaryDark,
    primaryContainer = TurnoPrimaryContainerDark,
    onPrimaryContainer = TurnoOnPrimaryContainerDark,
    secondary = TurnoSecondaryDark,
    background = TurnoBackgroundDark,
    surface = TurnoSurfaceDark,
    onBackground = Color(0xFFF8FAFC),
    onSurface = Color(0xFFF8FAFC),
    onSurfaceVariant = Color(0xFFCBD5E1),
    error = Color(0xFFF87171),
)

private val LightColorScheme = lightColorScheme(
    primary = TurnoPrimary,
    onPrimary = TurnoOnPrimary,
    primaryContainer = TurnoPrimaryContainer,
    onPrimaryContainer = TurnoOnPrimaryContainer,
    secondary = TurnoSecondary,
    onSecondary = TurnoOnSecondary,
    secondaryContainer = TurnoSecondaryContainer,
    onSecondaryContainer = TurnoOnSecondaryContainer,
    background = TurnoBackground,
    surface = TurnoSurface,
    surfaceVariant = TurnoSurfaceVariant,
    onBackground = TurnoOnSurface,
    onSurface = TurnoOnSurface,
    onSurfaceVariant = TurnoOnSurfaceVariant,
    outline = TurnoOutline,
    error = TurnoError,
    errorContainer = TurnoErrorContainer,
    onErrorContainer = TurnoOnErrorContainer,
)

@Composable
fun TurnoFlowMobileTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content,
    )
}
