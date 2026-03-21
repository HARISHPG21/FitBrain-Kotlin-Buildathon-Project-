package com.fitbrain.data.api

import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.darwin.Darwin

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = Darwin

actual fun getPlatformBaseUrl(): String = "http://localhost:8000"
