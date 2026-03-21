package com.fitbrain.ui.progress

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fitbrain.data.models.ProgressResponse
import com.fitbrain.data.repository.FitBrainRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class ProgressUiState(
    val progress: ProgressResponse? = null,
    val isLoading: Boolean = false,
    val error: String? = null
)

class ProgressViewModel : ViewModel() {

    private val repo = FitBrainRepository.instance
    private val _uiState = MutableStateFlow(ProgressUiState())
    val uiState: StateFlow<ProgressUiState> = _uiState.asStateFlow()

    fun loadProgress(userId: String) {
        _uiState.value = ProgressUiState(isLoading = true)
        viewModelScope.launch {
            repo.getProgress(userId).fold(
                onSuccess = { progress ->
                    _uiState.value = ProgressUiState(progress = progress)
                },
                onFailure = { e ->
                    _uiState.value = ProgressUiState(error = e.message ?: "Failed to load progress")
                }
            )
        }
    }
}
