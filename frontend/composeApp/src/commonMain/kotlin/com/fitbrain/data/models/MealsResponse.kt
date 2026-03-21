package com.fitbrain.data.models

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class MealsResponse(
    val breakfast: MealItem,
    val lunch: MealItem,
    val snack: MealItem,
    @SerialName("total_calories") val totalCalories: Int,
    @SerialName("total_protein_g") val totalProteinG: Double,
    @SerialName("calorie_gap_filled") val calorieGapFilled: Int? = null
)
