package com.fitbrain.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val InsightBackground = Color(0xFFEEEDFE)
private val InsightLabelColor = Color(0xFF3C3489)
private val InsightTextColor = Color(0xFF26215C)

@Composable
fun AgentInsightCard(
    insight: String,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(InsightBackground)
            .padding(16.dp)
    ) {
        Text(
            text = "Agent insight",
            color = InsightLabelColor,
            fontWeight = FontWeight.Bold,
            fontSize = 12.sp,
            letterSpacing = 0.5.sp
        )
        Spacer(modifier = Modifier.height(6.dp))
        Text(
            text = insight,
            color = InsightTextColor,
            fontSize = 14.sp,
            lineHeight = 20.sp
        )
    }
}
