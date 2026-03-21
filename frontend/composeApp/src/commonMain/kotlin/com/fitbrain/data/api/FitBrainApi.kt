package com.fitbrain.data.api

import com.fitbrain.data.models.BriefResponse
import com.fitbrain.data.models.MealsResponse
import com.fitbrain.data.models.OnboardingResponse
import com.fitbrain.data.models.ProgressResponse
import com.fitbrain.data.models.UserProfile
import com.fitbrain.data.models.WorkoutResponse
import io.ktor.client.call.body
import io.ktor.client.request.get
import io.ktor.client.request.post
import io.ktor.client.request.setBody
import io.ktor.http.ContentType
import io.ktor.http.contentType

class FitBrainApi {
    private val client = createHttpClient()
    private val baseUrl = getPlatformBaseUrl()

    suspend fun onboard(profile: UserProfile): OnboardingResponse =
        client.post("$baseUrl/api/onboarding") {
            contentType(ContentType.Application.Json)
            setBody(profile)
        }.body()

    suspend fun getBrief(userId: String): BriefResponse =
        client.get("$baseUrl/api/brief/$userId").body()

    suspend fun getWorkout(userId: String): WorkoutResponse =
        client.get("$baseUrl/api/workout/$userId").body()

    suspend fun getMeals(userId: String): MealsResponse =
        client.get("$baseUrl/api/meals/$userId").body()

    suspend fun getProgress(userId: String): ProgressResponse =
        client.get("$baseUrl/api/progress/$userId").body()
}
