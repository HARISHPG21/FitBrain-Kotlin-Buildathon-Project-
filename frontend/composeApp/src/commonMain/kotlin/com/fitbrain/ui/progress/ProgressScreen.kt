package com.fitbrain.ui.progress

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.fitbrain.ui.components.AgentInsightCard
import com.fitbrain.ui.components.BottomNavBar
import com.fitbrain.ui.components.MetricCard
import com.fitbrain.ui.components.MetricStatus
import com.fitbrain.ui.components.NavTab

@Composable
fun ProgressScreen(
    userId: String,
    currentTab: NavTab,
    onTabSelected: (NavTab) -> Unit,
    viewModel: ProgressViewModel = viewModel { ProgressViewModel() }
) {
    val state by viewModel.uiState.collectAsState()

    LaunchedEffect(userId) { viewModel.loadProgress(userId) }

    Column(modifier = Modifier.fillMaxSize().background(Color(0xFFF8FAFC))) {
        Column(
            modifier = Modifier
                .weight(1f)
                .verticalScroll(rememberScrollState())
                .padding(20.dp)
        ) {
            Spacer(Modifier.height(24.dp))

            when {
                state.isLoading -> {
                    Box(Modifier.fillMaxWidth().height(200.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF3B82F6))
                    }
                }

                state.error != null -> {
                    Text("⚠ ${state.error}", color = Color(0xFFEF4444))
                }

                state.progress != null -> {
                    val p = state.progress!!

                    Text("Weekly progress", fontSize = 22.sp, fontWeight = FontWeight.Bold, color = Color(0xFF1E293B))
                    Text(p.period, fontSize = 13.sp, color = Color(0xFF94A3B8))

                    Spacer(Modifier.height(16.dp))

                    // 2×2 grid of metric cards
                    val metrics = listOf(
                        Triple("Avg sleep", "${p.avgSleepHours}h", if (p.avgSleepHours >= 7) MetricStatus.GOOD else MetricStatus.LOW),
                        Triple("Workouts", "${p.workoutsCompleted}", if (p.workoutsCompleted >= 4) MetricStatus.GOOD else MetricStatus.WARNING),
                        Triple("Avg calories", "${p.avgCaloriesConsumed}", MetricStatus.NEUTRAL),
                        Triple("Streak", "${p.currentStreakDays} days", if (p.currentStreakDays >= 3) MetricStatus.GOOD else MetricStatus.NEUTRAL)
                    )

                    LazyVerticalGrid(
                        columns = GridCells.Fixed(2),
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp),
                        modifier = Modifier.height(200.dp)
                    ) {
                        items(metrics) { (label, value, status) ->
                            MetricCard(label = label, value = value, status = status)
                        }
                    }

                    Spacer(Modifier.height(16.dp))

                    AgentInsightCard(insight = p.weeklyNote)

                    if (p.patterns.isNotEmpty()) {
                        Spacer(Modifier.height(16.dp))
                        Text("Patterns detected", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF475569))
                        Spacer(Modifier.height(8.dp))
                        p.patterns.forEach { pattern ->
                            Text("• $pattern", fontSize = 13.sp, color = Color(0xFF64748B), lineHeight = 20.sp)
                            Spacer(Modifier.height(4.dp))
                        }
                    }

                    Spacer(Modifier.height(16.dp))
                }
            }
        }

        BottomNavBar(currentTab = currentTab, onTabSelected = onTabSelected)
    }
}
