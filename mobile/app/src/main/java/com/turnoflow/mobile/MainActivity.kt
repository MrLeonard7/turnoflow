package com.turnoflow.mobile

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.turnoflow.mobile.ui.navigation.AppNavigation
import com.turnoflow.mobile.ui.theme.TurnoFlowMobileTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val appContainer = (application as TurnoFlowApplication).appContainer
        setContent {
            TurnoFlowMobileTheme {
                AppNavigation(appContainer = appContainer)
            }
        }
    }
}
