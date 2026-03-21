package com.fitbrain.ui.brief

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fitbrain.data.models.BriefResponse
import com.fitbrain.data.repository.FitBrainRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class BriefUiState(
    val brief: BriefResponse? = null,
    val isLoading: Boolean = false,
    val error: String? = null
)

class BriefViewModel : ViewModel() {

    private val repo = FitBrainRepository.instance
    private val _uiState = MutableStateFlow(BriefUiState())
    val uiState: StateFlow<BriefUiState> = _uiState.asStateFlow()

    fun loadBrief(userId: String) {
        _uiState.value = BriefUiState(isLoading = true)
        viewModelScope.launch {
            repo.getBrief(userId).fold(
                onSuccess = { brief ->
                    _uiState.value = BriefUiState(brief = brief)
                },
                onFailure = { e ->
                    _uiState.value = BriefUiState(error = e.message ?: "Failed to load brief")
                }
            )
        }
    }
}
