package com.fitbrain.data.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class WorkoutResponse(
    val type: String,
    @SerialName("duration_minutes") val durationMinutes: Int,
    val intensity: String,
    val exercises: List<WorkoutExercise>,
    val reasoning: String
)
