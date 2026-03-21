package com.fitbrain.data.api

import com.fitbrain.util.ApiConfig
import io.ktor.client.engine.HttpClientEngineFactory
import io.ktor.client.engine.okhttp.OkHttp

actual fun httpClientEngineFactory(): HttpClientEngineFactory<*> = OkHttp

actual fun getPlatformBaseUrl(): String = ApiConfig.BASE_URL
