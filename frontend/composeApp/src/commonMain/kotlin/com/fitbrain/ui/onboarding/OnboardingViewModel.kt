package com.fitbrain.ui.onboarding

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fitbrain.data.models.UserProfile
import com.fitbrain.data.repository.FitBrainRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class OnboardingUiState(
    val name: String = "Vikram",
    val selectedGoal: String = "lose_weight",
    val isLoading: Boolean = false,
    val error: String? = null,
    val navigateToUserId: String? = null
)

class OnboardingViewModel : ViewModel() {

    private val repo = FitBrainRepository.instance
    private val _uiState = MutableStateFlow(OnboardingUiState())
    val uiState: StateFlow<OnboardingUiState> = _uiState.asStateFlow()

    fun onNameChanged(name: String) {
        _uiState.value = _uiState.value.copy(name = name)
    }

    fun onGoalSelected(goal: String) {
        _uiState.value = _uiState.value.copy(selectedGoal = goal)
    }

    fun onSubmit() {
        val state = _uiState.value
        if (state.name.isBlank()) return

        _uiState.value = state.copy(isLoading = true, error = null)
        viewModelScope.launch {
            repo.onboard(
                UserProfile(
                    name = state.name.trim(),
                    goal = state.selectedGoal,
                    googleFitConnected = true,
                    sleepTrackerConnected = true
                )
            ).fold(
                onSuccess = { res ->
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        navigateToUserId = res.userId
                    )
                },
                onFailure = { e ->
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        error = e.message ?: "Connection failed. Is the backend running?"
                    )
                }
            )
        }
    }

    fun onNavigationConsumed() {
        _uiState.value = _uiState.value.copy(navigateToUserId = null)
    }
}
