package com.fitbrain.data.api

import com.fitbrain.util.ApiConfig
import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.js.Js

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = Js

actual fun getPlatformBaseUrl(): String = ApiConfig.BASE_URL
