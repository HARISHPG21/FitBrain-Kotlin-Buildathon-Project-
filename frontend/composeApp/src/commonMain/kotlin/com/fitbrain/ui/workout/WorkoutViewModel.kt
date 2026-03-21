package com.fitbrain.ui.workout

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fitbrain.data.models.WorkoutResponse
import com.fitbrain.data.repository.FitBrainRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class WorkoutUiState(
    val workout: WorkoutResponse? = null,
    val isLoading: Boolean = false,
    val error: String? = null
)

class WorkoutViewModel : ViewModel() {

    private val repo = FitBrainRepository.instance
    private val _uiState = MutableStateFlow(WorkoutUiState())
    val uiState: StateFlow<WorkoutUiState> = _uiState.asStateFlow()

    fun loadWorkout(userId: String) {
        _uiState.value = WorkoutUiState(isLoading = true)
        viewModelScope.launch {
            repo.getWorkout(userId).fold(
                onSuccess = { workout ->
                    _uiState.value = WorkoutUiState(workout = workout)
                },
                onFailure = { e ->
                    _uiState.value = WorkoutUiState(error = e.message ?: "Failed to load workout")
                }
            )
        }
    }
}
