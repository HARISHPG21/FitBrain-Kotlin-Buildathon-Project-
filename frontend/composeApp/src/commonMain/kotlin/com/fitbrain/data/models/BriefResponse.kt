package com.fitbrain.data.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class SleepData(
    val hours: Double,
    val quality: Int,
    @SerialName("deep_sleep_hours") val deepSleepHours: Double,
    val status: String,
    val source: String = "mock"
)

@Serializable
data class StepsData(
    val count: Int,
    @SerialName("calories_burned") val caloriesBurned: Int,
    @SerialName("active_minutes") val activeMinutes: Int,
    @SerialName("heart_rate_avg") val heartRateAvg: Int,
    val status: String,
    val source: String = "mock"
)

@Serializable
data class WorkoutExercise(
    val name: String,
    val sets: Int? = null,
    val reps: Int? = null,
    @SerialName("duration_seconds") val durationSeconds: Int? = null,
    val notes: String? = null
)

@Serializable
data class WorkoutPlan(
    val type: String,
    @SerialName("duration_minutes") val durationMinutes: Int,
    val intensity: String,
    val exercises: List<WorkoutExercise>,
    val reasoning: String
)

@Serializable
data class MealItem(
    val name: String,
    val calories: Int,
    @SerialName("protein_g") val proteinG: Double,
    @SerialName("carbs_g") val carbsG: Double,
    @SerialName("fat_g") val fatG: Double
)

@Serializable
data class MealPlan(
    val breakfast: MealItem,
    val lunch: MealItem,
    val snack: MealItem,
    @SerialName("total_calories") val totalCalories: Int,
    @SerialName("total_protein_g") val totalProteinG: Double
)

@Serializable
data class BriefResponse(
    @SerialName("user_name") val userName: String,
    val date: String,
    @SerialName("agent_insight") val agentInsight: String,
    val sleep: SleepData,
    val steps: StepsData,
    @SerialName("calorie_gap") val calorieGap: Int,
    @SerialName("recovery_score") val recoveryScore: Int,
    val workout: WorkoutPlan,
    val meals: MealPlan,
    @SerialName("weekly_note") val weeklyNote: String
)
