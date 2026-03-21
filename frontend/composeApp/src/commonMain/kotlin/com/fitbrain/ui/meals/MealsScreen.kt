package com.fitbrain.ui.meals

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
import com.fitbrain.ui.components.BottomNavBar
import com.fitbrain.ui.components.MealCard
import com.fitbrain.ui.components.NavTab

@Composable
fun MealsScreen(
    userId: String,
    currentTab: NavTab,
    onTabSelected: (NavTab) -> Unit,
    viewModel: MealsViewModel = viewModel { MealsViewModel() }
) {
    val state by viewModel.uiState.collectAsState()

    LaunchedEffect(userId) { viewModel.loadMeals(userId) }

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

                state.meals != null -> {
                    val meals = state.meals!!

                    Text("Today's meals", fontSize = 22.sp, fontWeight = FontWeight.Bold, color = Color(0xFF1E293B))
                    Spacer(Modifier.height(2.dp))
                    val gapText = if ((meals.calorieGapFilled ?: 0) >= 0) "Calorie target met ✓" else "Still ${meals.calorieGapFilled} kcal short"
                    Text(gapText, fontSize = 13.sp, color = Color(0xFF22C55E), fontWeight = FontWeight.Medium)

                    Spacer(Modifier.height(16.dp))

                    MealCard(title = "BREAKFAST", meal = meals.breakfast)
                    Spacer(Modifier.height(10.dp))
                    MealCard(title = "LUNCH", meal = meals.lunch)
                    Spacer(Modifier.height(10.dp))
                    MealCard(title = "SNACK", meal = meals.snack)

                    Spacer(Modifier.height(16.dp))

                    // Summary row
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        SummaryChip(
                            label = "Total",
                            value = "${meals.totalCalories} kcal",
                            bg = Color(0xFFDCFCE7),
                            textColor = Color(0xFF166534),
                            modifier = Modifier.weight(1f)
                        )
                        SummaryChip(
                            label = "Protein",
                            value = "${meals.totalProteinG.toInt()}g",
                            bg = Color(0xFFEEEDFE),
                            textColor = Color(0xFF3C3489),
                            modifier = Modifier.weight(1f)
                        )
                    }

                    Spacer(Modifier.height(16.dp))
                }
            }
        }

        BottomNavBar(currentTab = currentTab, onTabSelected = onTabSelected)
    }
}

@Composable
private fun SummaryChip(
    label: String,
    value: String,
    bg: Color,
    textColor: Color,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .background(bg, RoundedCornerShape(10.dp))
            .padding(12.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(label, fontSize = 11.sp, color = textColor.copy(alpha = 0.7f))
        Spacer(Modifier.height(2.dp))
        Text(value, fontSize = 18.sp, fontWeight = FontWeight.Bold, color = textColor)
    }
}
