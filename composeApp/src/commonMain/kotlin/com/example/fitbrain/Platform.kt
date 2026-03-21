package com.example.fitbrain

interface Platform {
    val name: String
}

expect fun getPlatform(): Platform