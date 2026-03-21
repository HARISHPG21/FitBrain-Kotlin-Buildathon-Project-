package com.fitbrain.data.api

import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.okhttp.OkHttp

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = OkHttp

actual fun getPlatformBaseUrl(): String = "http://10.0.2.2:8000"
