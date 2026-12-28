package com.turnoflow.mobile.data.remote

import com.google.gson.JsonParser

object ApiErrorParser {

    fun extractDetail(rawErrorBody: String?): String? {
        if (rawErrorBody.isNullOrBlank()) return null

        return runCatching {
            val root = JsonParser.parseString(rawErrorBody)
            if (!root.isJsonObject) return@runCatching null
            val detailElement = root.asJsonObject.get("detail") ?: return@runCatching null

            when {
                detailElement.isJsonPrimitive && detailElement.asJsonPrimitive.isString -> {
                    detailElement.asString.trim().takeIf { it.isNotEmpty() }
                }
                detailElement.isJsonArray -> {
                    val messages = detailElement.asJsonArray.mapNotNull { item ->
                        if (item.isJsonObject && item.asJsonObject.has("msg")) {
                            item.asJsonObject.get("msg").asString.trim().takeIf { it.isNotEmpty() }
                        } else {
                            null
                        }
                    }
                    messages.joinToString(". ").takeIf { it.isNotEmpty() }
                }
                else -> null
            }
        }.getOrNull()
    }
}
