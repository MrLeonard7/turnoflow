package com.turnoflow.mobile.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.turnoflow.mobile.core.AppContainer
import com.turnoflow.mobile.ui.login.LoginScreen
import com.turnoflow.mobile.ui.login.LoginViewModel
import com.turnoflow.mobile.ui.turnos.TurnoDetailScreen
import com.turnoflow.mobile.ui.turnos.TurnosListScreen
import com.turnoflow.mobile.ui.turnos.TurnosViewModel

private object Routes {
    const val LOGIN = "login"
    const val TURNOS = "turnos"
    const val TURNO_DETAIL = "turnos/{turnoId}"

    fun turnoDetail(turnoId: Int): String = "turnos/$turnoId"
}

@Composable
fun AppNavigation(appContainer: AppContainer) {
    val navController = rememberNavController()
    val startDestination = remember {
        if (appContainer.sessionManager.isLoggedIn()) Routes.TURNOS else Routes.LOGIN
    }
    var sessionExpiredNotice by remember { mutableStateOf<String?>(null) }

    val turnosViewModel: TurnosViewModel = viewModel(
        factory = TurnosViewModel.provideFactory(
            authRepository = appContainer.authRepository,
            turnoRepository = appContainer.turnoRepository,
        ),
    )

    LaunchedEffect(appContainer) {
        appContainer.sessionExpiredEvents.collect { message ->
            sessionExpiredNotice = message
            turnosViewModel.logout()
            navController.navigate(Routes.LOGIN) {
                popUpTo(0) { inclusive = true }
                launchSingleTop = true
            }
        }
    }

    NavHost(
        navController = navController,
        startDestination = startDestination,
    ) {
        composable(Routes.LOGIN) {
            val loginViewModel: LoginViewModel = viewModel(
                factory = LoginViewModel.provideFactory(appContainer.authRepository),
            )
            LoginScreen(
                viewModel = loginViewModel,
                sessionMessage = sessionExpiredNotice,
                onLoginSuccess = {
                    sessionExpiredNotice = null
                    turnosViewModel.refreshSessionInfo()
                    navController.navigate(Routes.TURNOS) {
                        popUpTo(Routes.LOGIN) { inclusive = true }
                        launchSingleTop = true
                    }
                },
            )
        }

        composable(Routes.TURNOS) {
            TurnosListScreen(
                viewModel = turnosViewModel,
                onTurnoClick = { turnoId ->
                    navController.navigate(Routes.turnoDetail(turnoId))
                },
                onLogout = {
                    sessionExpiredNotice = null
                    navController.navigate(Routes.LOGIN) {
                        popUpTo(0) { inclusive = true }
                        launchSingleTop = true
                    }
                },
            )
        }

        composable(
            route = Routes.TURNO_DETAIL,
            arguments = listOf(
                navArgument("turnoId") { type = NavType.IntType },
            ),
        ) { backStackEntry ->
            val turnoId = backStackEntry.arguments?.getInt("turnoId") ?: return@composable
            TurnoDetailScreen(
                turnoId = turnoId,
                viewModel = turnosViewModel,
                onNavigateBack = {
                    navController.popBackStack()
                },
            )
        }
    }
}
