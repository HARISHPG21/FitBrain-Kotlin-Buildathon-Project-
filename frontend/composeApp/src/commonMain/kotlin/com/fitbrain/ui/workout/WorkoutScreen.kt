package com.fitbrain.ui.workout

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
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
import com.fitbrain.data.models.WorkoutExercise
import com.fitbrain.ui.components.AgentInsightCard
import com.fitbrain.ui.components.BottomNavBar
import com.fitbrain.ui.components.NavTab

@Composable
fun WorkoutScreen(
    userId: String,
    currentTab: NavTab,
    onTabSelected: (NavTab) -> Unit,
    viewModel: WorkoutViewModel = viewModel { WorkoutViewModel() }
) {
    val state by viewModel.uiState.collectAsState()

    LaunchedEffect(userId) { viewModel.loadWorkout(userId) }

    Column(modifier = Modifier.fillMaxSize().background(Color(0xFFF8FAFC))) {
        LazyColumn(
            modifier = Modifier.weight(1f).padding(horizontal = 20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item { Spacer(Modifier.height(24.dp)) }

            when {
                state.isLoading -> item {
                    Box(Modifier.fillMaxWidth().height(200.dp), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF3B82F6))
                    }
                }

                state.error != null -> item {
                    Text("⚠ ${state.error}", color = Color(0xFFEF4444))
                }

                state.workout != null -> {
                    val w = state.workout!!

                    item {
                        Text("Today's workout", fontSize = 22.sp, fontWeight = FontWeight.Bold, color = Color(0xFF1E293B))
                        Spacer(Modifier.height(2.dp))
                        Text(
                            "${w.type.replaceFirstChar { it.uppercase() }} · ${w.durationMinutes} min · ${w.intensity} intensity",
                            fontSize = 13.sp,
                            color = Color(0xFF22C55E),
                            fontWeight = FontWeight.Medium
                        )
                    }

                    items(w.exercises) { exercise ->
                        ExerciseRow(exercise)
                    }

                    item {
                        Spacer(Modifier.height(4.dp))
                        AgentInsightCard(insight = w.reasoning)
                        Spacer(Modifier.height(16.dp))
                    }
                }
            }
        }

        BottomNavBar(currentTab = currentTab, onTabSelected = onTabSelected)
    }
}

@Composable
private fun ExerciseRow(exercise: WorkoutExercise) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
    ) {
        Row(
            modifier = Modifier.padding(14.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                exercise.name,
                fontSize = 14.sp,
                fontWeight = FontWeight.Medium,
                color = Color(0xFF1E293B),
                modifier = Modifier.weight(1f)
            )
            val detail = when {
                exercise.sets != null && exercise.reps != null ->
                    "${exercise.sets} × ${exercise.reps}"
                exercise.durationSeconds != null ->
                    "${exercise.durationSeconds / 60}m ${exercise.durationSeconds % 60}s"
                else -> ""
            }
            if (detail.isNotBlank()) {
                Text(detail, fontSize = 13.sp, color = Color(0xFF64748B), fontWeight = FontWeight.SemiBold)
            }
        }
    }
}
