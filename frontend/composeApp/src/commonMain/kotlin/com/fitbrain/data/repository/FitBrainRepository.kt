package com.fitbrain.data.repository

import com.fitbrain.data.api.FitBrainApi
import com.fitbrain.data.models.BriefResponse
import com.fitbrain.data.models.MealsResponse
import com.fitbrain.data.models.OnboardingResponse
import com.fitbrain.data.models.ProgressResponse
import com.fitbrain.data.models.UserProfile
import com.fitbrain.data.models.WorkoutResponse

class FitBrainRepository {

    private val api = FitBrainApi()

    suspend fun onboard(profile: UserProfile): Result<OnboardingResponse> = runCatching {
        api.onboard(profile)
    }

    suspend fun getBrief(userId: String): Result<BriefResponse> = runCatching {
        api.getBrief(userId)
    }

    suspend fun getWorkout(userId: String): Result<WorkoutResponse> = runCatching {
        api.getWorkout(userId)
    }

    suspend fun getMeals(userId: String): Result<MealsResponse> = runCatching {
        api.getMeals(userId)
    }

    suspend fun getProgress(userId: String): Result<ProgressResponse> = runCatching {
        api.getProgress(userId)
    }

    companion object {
        val instance: FitBrainRepository by lazy { FitBrainRepository() }
    }
}
