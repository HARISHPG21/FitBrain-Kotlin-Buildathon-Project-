package com.fitbrain.util

/**
 * Backend base URL (no trailing slash).
 * Production: Render deployment.
 * For local dev, temporarily set to:
 *   - Android emulator: http://10.0.2.2:8000
 *   - iOS / desktop / web: http://localhost:8000
 */
object ApiConfig {
    const val BASE_URL = "https://fitbrain.onrender.com"
}
