package com.fitbrain.data.api

import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.js.Js

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = Js

actual fun getPlatformBaseUrl(): String = "http://localhost:8000"
