package com.fitbrain.data.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ProgressResponse(
    @SerialName("user_name") val userName: String,
    val period: String,
    @SerialName("avg_sleep_hours") val avgSleepHours: Double,
    @SerialName("avg_sleep_quality") val avgSleepQuality: Int,
    @SerialName("avg_steps") val avgSteps: Int,
    @SerialName("avg_calories_consumed") val avgCaloriesConsumed: Int,
    @SerialName("workouts_completed") val workoutsCompleted: Int,
    @SerialName("current_streak_days") val currentStreakDays: Int,
    @SerialName("recovery_score") val recoveryScore: Int,
    @SerialName("calorie_gap") val calorieGap: Int,
    val patterns: List<String>,
    @SerialName("weekly_note") val weeklyNote: String
)
