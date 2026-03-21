package com.fitbrain.ui.meals

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fitbrain.data.models.MealsResponse
import com.fitbrain.data.repository.FitBrainRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class MealsUiState(
    val meals: MealsResponse? = null,
    val isLoading: Boolean = false,
    val error: String? = null
)

class MealsViewModel : ViewModel() {

    private val repo = FitBrainRepository.instance
    private val _uiState = MutableStateFlow(MealsUiState())
    val uiState: StateFlow<MealsUiState> = _uiState.asStateFlow()

    fun loadMeals(userId: String) {
        _uiState.value = MealsUiState(isLoading = true)
        viewModelScope.launch {
            repo.getMeals(userId).fold(
                onSuccess = { meals ->
                    _uiState.value = MealsUiState(meals = meals)
                },
                onFailure = { e ->
                    _uiState.value = MealsUiState(error = e.message ?: "Failed to load meals")
                }
            )
        }
    }
}
