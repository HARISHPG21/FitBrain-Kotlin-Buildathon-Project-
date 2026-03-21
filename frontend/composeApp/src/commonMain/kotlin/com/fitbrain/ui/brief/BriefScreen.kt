package com.fitbrain.ui.brief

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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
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
import com.fitbrain.ui.components.MetricCard
import com.fitbrain.ui.components.MetricStatus

@Composable
fun BriefScreen(
    userId: String,
    onNavigateToWorkout: () -> Unit,
    onNavigateToMeals: () -> Unit,
    onNavigateToProgress: () -> Unit,
    viewModel: BriefViewModel = viewModel { BriefViewModel() }
) {
    val state by viewModel.uiState.collectAsState()

    LaunchedEffect(userId) { viewModel.loadBrief(userId) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFFF8FAFC))
    ) {
        Column(
            modifier = Modifier
                .weight(1f)
                .verticalScroll(rememberScrollState())
                .padding(24.dp)
        ) {
            Spacer(Modifier.height(24.dp))

            when {
                state.isLoading -> {
                    Box(Modifier.fillMaxWidth().height(300.dp), contentAlignment = Alignment.Center) {
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            CircularProgressIndicator(color = Color(0xFF3B82F6))
                            Spacer(Modifier.height(16.dp))
                            Text("Agent is analysing your health data…", color = Color(0xFF64748B), fontSize = 14.sp)
                        }
                    }
                }

                state.error != null -> {
                    Text("⚠ ${state.error}", color = Color(0xFFEF4444), fontSize = 14.sp)
                }

                state.brief != null -> {
                    val brief = state.brief!!

                    Text(
                        "Good morning, ${brief.userName} 👋",
                        fontSize = 22.sp,
                        fontWeight = FontWeight.Bold,
                        color = Color(0xFF1E293B)
                    )
                    Text(brief.date, fontSize = 13.sp, color = Color(0xFF94A3B8))

                    Spacer(Modifier.height(20.dp))

                    AgentInsightCard(insight = brief.agentInsight)

                    Spacer(Modifier.height(20.dp))

                    // Metrics row
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        val sleepStatus = when (brief.sleep.status) {
                            "good" -> MetricStatus.GOOD
                            "low"  -> MetricStatus.LOW
                            else   -> MetricStatus.WARNING
                        }
                        val stepsStatus = when (brief.steps.status) {
                            "great", "good" -> MetricStatus.GOOD
                            "low"           -> MetricStatus.WARNING
                            else            -> MetricStatus.NEUTRAL
                        }
                        val calorieStatus = if (brief.calorieGap < -200) MetricStatus.WARNING else MetricStatus.GOOD

                        MetricCard(
                            label = "Sleep",
                            value = "${brief.sleep.hours}h",
                            status = sleepStatus,
                            subtitle = "${brief.sleep.quality}% quality",
                            modifier = Modifier.weight(1f)
                        )
                        MetricCard(
                            label = "Steps",
                            value = "${brief.steps.count}",
                            status = stepsStatus,
                            modifier = Modifier.weight(1f)
                        )
                        MetricCard(
                            label = "Cal gap",
                            value = "${brief.calorieGap}",
                            status = calorieStatus,
                            modifier = Modifier.weight(1f)
                        )
                    }

                    Spacer(Modifier.height(12.dp))

                    // Recovery badge
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(Color(0xFFF1F5F9), RoundedCornerShape(10.dp))
                            .padding(12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text("Recovery score", fontSize = 13.sp, color = Color(0xFF64748B))
                        Text(
                            "${brief.recoveryScore}%",
                            fontSize = 16.sp,
                            fontWeight = FontWeight.Bold,
                            color = if (brief.recoveryScore >= 70) Color(0xFF22C55E) else Color(0xFFF59E0B)
                        )
                    }

                    Spacer(Modifier.height(20.dp))

                    Button(
                        onClick = onNavigateToWorkout,
                        modifier = Modifier.fillMaxWidth().height(52.dp),
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF3B82F6))
                    ) {
                        Text("See today's plan →", fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
        }
    }
}
