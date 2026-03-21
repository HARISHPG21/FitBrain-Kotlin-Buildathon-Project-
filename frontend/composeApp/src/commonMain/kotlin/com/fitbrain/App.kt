package com.fitbrain

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import com.fitbrain.ui.brief.BriefScreen
import com.fitbrain.ui.components.NavTab
import com.fitbrain.ui.meals.MealsScreen
import com.fitbrain.ui.onboarding.OnboardingScreen
import com.fitbrain.ui.progress.ProgressScreen
import com.fitbrain.ui.workout.WorkoutScreen

private sealed class Screen {
    object Onboarding : Screen()
    data class Main(val userId: String, val tab: NavTab = NavTab.BRIEF) : Screen()
}

@Composable
fun App() {
    var screen by remember { mutableStateOf<Screen>(Screen.Onboarding) }

    when (val s = screen) {
        is Screen.Onboarding -> {
            OnboardingScreen(
                onNavigateToBrief = { userId ->
                    screen = Screen.Main(userId = userId, tab = NavTab.BRIEF)
                }
            )
        }

        is Screen.Main -> {
            val onTabSelected: (NavTab) -> Unit = { tab ->
                screen = s.copy(tab = tab)
            }

            when (s.tab) {
                NavTab.BRIEF -> BriefScreen(
                    userId = s.userId,
                    onNavigateToWorkout = { screen = s.copy(tab = NavTab.WORKOUT) },
                    onNavigateToMeals   = { screen = s.copy(tab = NavTab.MEALS) },
                    onNavigateToProgress = { screen = s.copy(tab = NavTab.PROGRESS) }
                )
                NavTab.WORKOUT -> WorkoutScreen(
                    userId = s.userId,
                    currentTab = NavTab.WORKOUT,
                    onTabSelected = onTabSelected
                )
                NavTab.MEALS -> MealsScreen(
                    userId = s.userId,
                    currentTab = NavTab.MEALS,
                    onTabSelected = onTabSelected
                )
                NavTab.PROGRESS -> ProgressScreen(
                    userId = s.userId,
                    currentTab = NavTab.PROGRESS,
                    onTabSelected = onTabSelected
                )
            }
        }
    }
}
