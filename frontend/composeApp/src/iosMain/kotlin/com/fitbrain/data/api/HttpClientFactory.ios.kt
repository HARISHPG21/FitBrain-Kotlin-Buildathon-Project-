package com.fitbrain.data.api

import com.fitbrain.util.ApiConfig
import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.darwin.Darwin

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = Darwin

actual fun getPlatformBaseUrl(): String = ApiConfig.BASE_URL
