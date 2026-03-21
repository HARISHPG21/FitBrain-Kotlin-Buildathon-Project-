package com.fitbrain.data.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class UserProfile(
    val name: String,
    val age: Int = 25,
    @SerialName("weight_kg") val weightKg: Double = 70.0,
    @SerialName("height_cm") val heightCm: Double = 175.0,
    val goal: String = "stay_active",
    @SerialName("activity_level") val activityLevel: String = "moderate",
    @SerialName("dietary_preferences") val dietaryPreferences: List<String> = emptyList(),
    @SerialName("google_fit_connected") val googleFitConnected: Boolean = true,
    @SerialName("sleep_tracker_connected") val sleepTrackerConnected: Boolean = true,
    @SerialName("nutrition_connected") val nutritionConnected: Boolean = false
)

@Serializable
data class OnboardingResponse(
    @SerialName("user_id") val userId: String,
    val name: String,
    val message: String
)
