package com.fitbrain.data.api

import com.fitbrain.util.ApiConfig
import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.cio.CIO

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = CIO

actual fun getPlatformBaseUrl(): String = ApiConfig.BASE_URL
