package com.fitbrain.data.api

import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.cio.CIO

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = CIO

actual fun getPlatformBaseUrl(): String = "http://localhost:8000"
