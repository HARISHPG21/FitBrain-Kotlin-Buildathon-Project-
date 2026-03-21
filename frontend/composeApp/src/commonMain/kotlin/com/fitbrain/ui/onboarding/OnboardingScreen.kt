package com.fitbrain.ui.onboarding

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel

private val goals = listOf(
    "lose_weight" to "Lose weight",
    "build_muscle" to "Build muscle",
    "run_5k" to "Run 5K",
    "stay_active" to "Stay active"
)

@Composable
fun OnboardingScreen(
    onNavigateToBrief: (String) -> Unit,
    viewModel: OnboardingViewModel = viewModel { OnboardingViewModel() }
) {
    val state by viewModel.uiState.collectAsState()

    LaunchedEffect(state.navigateToUserId) {
        state.navigateToUserId?.let { userId ->
            onNavigateToBrief(userId)
            viewModel.onNavigationConsumed()
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFFF8FAFC))
            .verticalScroll(rememberScrollState())
            .padding(24.dp)
    ) {
        Spacer(Modifier.height(48.dp))

        Text("FitBrain", fontSize = 32.sp, fontWeight = FontWeight.Bold, color = Color(0xFF1E293B))
        Text("Your personal health OS", fontSize = 16.sp, color = Color(0xFF64748B))

        Spacer(Modifier.height(32.dp))

        // Name input
        Text("Your name", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF475569))
        Spacer(Modifier.height(6.dp))
        OutlinedTextField(
            value = state.name,
            onValueChange = viewModel::onNameChanged,
            placeholder = { Text("Enter your name") },
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(10.dp),
            singleLine = true
        )

        Spacer(Modifier.height(24.dp))

        // Connect cards
        Text("Connected services", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF475569))
        Spacer(Modifier.height(10.dp))
        ConnectCard(label = "Google Fit", statusText = "Connected", statusColor = Color(0xFF22C55E))
        Spacer(Modifier.height(8.dp))
        ConnectCard(label = "Sleep tracker", statusText = "Connected", statusColor = Color(0xFF22C55E))
        Spacer(Modifier.height(8.dp))
        ConnectCard(label = "Nutrition", statusText = "Tap to add", statusColor = Color(0xFFF59E0B))

        Spacer(Modifier.height(24.dp))

        // Goal pills
        Text("Your goal", fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color(0xFF475569))
        Spacer(Modifier.height(10.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            goals.take(2).forEach { (key, label) ->
                GoalPill(label = label, selected = state.selectedGoal == key) {
                    viewModel.onGoalSelected(key)
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            goals.drop(2).forEach { (key, label) ->
                GoalPill(label = label, selected = state.selectedGoal == key) {
                    viewModel.onGoalSelected(key)
                }
            }
        }

        Spacer(Modifier.height(32.dp))

        // Error
        if (state.error != null) {
            Text(state.error!!, color = Color(0xFFEF4444), fontSize = 13.sp)
            Spacer(Modifier.height(12.dp))
        }

        // CTA
        Button(
            onClick = viewModel::onSubmit,
            enabled = !state.isLoading,
            modifier = Modifier.fillMaxWidth().height(52.dp),
            shape = RoundedCornerShape(12.dp),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF3B82F6))
        ) {
            if (state.isLoading) {
                CircularProgressIndicator(modifier = Modifier.size(20.dp), color = Color.White, strokeWidth = 2.dp)
            } else {
                Text("Let FitBrain learn me", fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
            }
        }

        Spacer(Modifier.height(32.dp))
    }
}

@Composable
private fun ConnectCard(label: String, statusText: String, statusColor: Color) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(Color.White, RoundedCornerShape(10.dp))
            .border(1.dp, Color(0xFFE2E8F0), RoundedCornerShape(10.dp))
            .padding(horizontal = 16.dp, vertical = 12.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, fontSize = 14.sp, fontWeight = FontWeight.Medium, color = Color(0xFF1E293B))
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            Box(modifier = Modifier.size(8.dp).clip(CircleShape).background(statusColor))
            Text(statusText, fontSize = 13.sp, color = statusColor, fontWeight = FontWeight.Medium)
        }
    }
}

@Composable
private fun GoalPill(label: String, selected: Boolean, onClick: () -> Unit) {
    val bg = if (selected) Color(0xFF3B82F6) else Color.White
    val textColor = if (selected) Color.White else Color(0xFF475569)
    val border = if (selected) Color(0xFF3B82F6) else Color(0xFFE2E8F0)
    Text(
        text = label,
        color = textColor,
        fontSize = 13.sp,
        fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal,
        modifier = Modifier
            .clip(RoundedCornerShape(20.dp))
            .background(bg)
            .border(1.dp, border, RoundedCornerShape(20.dp))
            .clickable(onClick = onClick)
            .padding(horizontal = 16.dp, vertical = 8.dp)
    )
}
