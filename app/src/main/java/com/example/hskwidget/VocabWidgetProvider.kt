package com.example.hskwidget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.view.View
import android.widget.RemoteViews

data class ThemePalette(val bgRes: Int, val title: Int, val accent: Int, val sub: Int)

class VocabWidgetProvider : AppWidgetProvider() {

    companion object {
        const val ACTION_REVEAL = "com.example.hskwidget.ACTION_REVEAL"
        const val ACTION_MASTERED = "com.example.hskwidget.ACTION_MASTERED"
        const val ACTION_FORGOT = "com.example.hskwidget.ACTION_FORGOT"
        const val ACTION_NEXT = "com.example.hskwidget.ACTION_NEXT"
        const val ACTION_PREV = "com.example.hskwidget.ACTION_PREV"
        const val ACTION_NEW_ROUND = "com.example.hskwidget.ACTION_NEW_ROUND"

        fun updateAllWidgets(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val ids = manager.getAppWidgetIds(ComponentName(context, VocabWidgetProvider::class.java))
            ids.forEach { updateWidget(context, manager, it) }
        }

        private fun actionPendingIntent(ctx: Context, action: String, reqCode: Int): PendingIntent {
            val intent = Intent(ctx, VocabWidgetProvider::class.java).apply { this.action = action }
            return PendingIntent.getBroadcast(
                ctx, reqCode, intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        fun updateWidget(ctx: Context, manager: AppWidgetManager, widgetId: Int) {
            val state = VocabRepository.getWidgetState(ctx)
            val themeIdx = VocabRepository.getThemeIndex(ctx)
            val views = RemoteViews(ctx.packageName, R.layout.vocab_widget)

            val palette = when (themeIdx) {
                1 -> ThemePalette(R.drawable.bg_widget_matcha, Color.parseColor("#2F4232"), Color.parseColor("#5CA972"), Color.parseColor("#6A826D"))
                2 -> ThemePalette(R.drawable.bg_widget_sky, Color.parseColor("#2C3E50"), Color.parseColor("#5D9CEC"), Color.parseColor("#6C7F93"))
                3 -> ThemePalette(R.drawable.bg_widget_dark, Color.parseColor("#F4F5F8"), Color.parseColor("#FFB86C"), Color.parseColor("#A6ACCD"))
                else -> ThemePalette(R.drawable.bg_widget_sakura, Color.parseColor("#4A3B39"), Color.parseColor("#FF7E8B"), Color.parseColor("#8C7270"))
            }

            views.setInt(R.id.widget_root, "setBackgroundResource", palette.bgRes)
            views.setTextColor(R.id.tv_deck_badge, palette.accent)
            views.setTextColor(R.id.tv_hanzi, palette.title)
            views.setTextColor(R.id.tv_meaning, palette.title)
            views.setTextColor(R.id.tv_ex_cn, palette.title)
            views.setTextColor(R.id.tv_pinyin, palette.accent)
            views.setTextColor(R.id.tv_done_title, palette.accent)
            views.setTextColor(R.id.tv_srs_level, palette.sub)
            views.setTextColor(R.id.tv_recall_hint, palette.sub)
            views.setTextColor(R.id.tv_ex_vi, palette.sub)
            views.setTextColor(R.id.tv_done_sub, palette.sub)
            views.setTextColor(R.id.btn_prev, palette.title)
            views.setTextColor(R.id.btn_next, palette.title)
            views.setTextColor(R.id.btn_forgot, palette.title)

            val openAppIntent = PendingIntent.getActivity(
                ctx, 100, Intent(ctx, MainActivity::class.java),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.tv_deck_badge, openAppIntent)
            views.setTextViewText(R.id.tv_deck_badge, "${state.deckName} • Còn ${state.remainingCount}/${state.totalCount}")

            val word = state.currentWord
            if (word == null) {
                views.setViewVisibility(R.id.layout_word_main, View.GONE)
                views.setViewVisibility(R.id.tv_recall_hint, View.GONE)
                views.setViewVisibility(R.id.layout_answer, View.GONE)
                views.setViewVisibility(R.id.layout_controls, View.GONE)
                views.setViewVisibility(R.id.btn_speak, View.GONE)
                views.setViewVisibility(R.id.tv_srs_level, View.GONE)
                views.setViewVisibility(R.id.layout_done, View.VISIBLE)

                val diff = state.nextReviewMillis - System.currentTimeMillis()
                val msg = if (state.totalCount == 0) "Deck trống, chạm tiêu đề để thêm từ!"
                else if (diff > 0) "⏰ Lịch ôn SRS tiếp theo: ${formatRemaining(diff)}"
                else "Đã hoàn thành lượt học!"
                views.setTextViewText(R.id.tv_done_sub, msg)
                views.setOnClickPendingIntent(R.id.btn_new_round, actionPendingIntent(ctx, ACTION_NEW_ROUND, 6))
            } else {
                views.setViewVisibility(R.id.layout_word_main, View.VISIBLE)
                views.setViewVisibility(R.id.layout_controls, View.VISIBLE)
                views.setViewVisibility(R.id.btn_speak, View.VISIBLE)
                views.setViewVisibility(R.id.tv_srs_level, View.VISIBLE)
                views.setViewVisibility(R.id.layout_done, View.GONE)

                views.setTextViewText(R.id.tv_hanzi, word.hanzi)
                views.setTextViewText(R.id.tv_emoji, word.emoji)
                views.setTextViewText(R.id.tv_srs_level, "Lv.${word.srsLevel}")

                val speakIntent = Intent(ctx, TtsService::class.java).apply {
                    putExtra("text", word.hanzi)
                }
                val speakPending = PendingIntent.getForegroundService(
                    ctx, 10, speakIntent,
                    PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
                )
                views.setOnClickPendingIntent(R.id.btn_speak, speakPending)

                if (state.isRevealed) {
                    views.setViewVisibility(R.id.tv_emoji, View.VISIBLE)
                    views.setViewVisibility(R.id.tv_recall_hint, View.GONE)
                    views.setViewVisibility(R.id.layout_answer, View.VISIBLE)

                    views.setTextViewText(R.id.tv_pinyin, word.pinyin)
                    views.setTextViewText(R.id.tv_meaning, word.meaning)
                    if (word.exCn.isNotBlank() || word.exVi.isNotBlank()) {
                        views.setViewVisibility(R.id.layout_example, View.VISIBLE)
                        views.setTextViewText(R.id.tv_ex_cn, word.exCn)
                        views.setTextViewText(R.id.tv_ex_vi, if (word.exVi.isNotBlank()) "↳ ${word.exVi}" else "")
                    } else {
                        views.setViewVisibility(R.id.layout_example, View.GONE)
                    }

                    views.setViewVisibility(R.id.btn_reveal, View.GONE)
                    views.setViewVisibility(R.id.btn_forgot, View.VISIBLE)
                    views.setViewVisibility(R.id.btn_mastered, View.VISIBLE)
                } else {
                    views.setViewVisibility(R.id.tv_emoji, View.GONE)
                    views.setViewVisibility(R.id.tv_recall_hint, View.VISIBLE)
                    views.setViewVisibility(R.id.layout_answer, View.GONE)

                    views.setViewVisibility(R.id.btn_reveal, View.VISIBLE)
                    views.setViewVisibility(R.id.btn_forgot, View.GONE)
                    views.setViewVisibility(R.id.btn_mastered, View.GONE)
                }

                views.setOnClickPendingIntent(R.id.btn_reveal, actionPendingIntent(ctx, ACTION_REVEAL, 1))
                views.setOnClickPendingIntent(R.id.btn_mastered, actionPendingIntent(ctx, ACTION_MASTERED, 2))
                views.setOnClickPendingIntent(R.id.btn_forgot, actionPendingIntent(ctx, ACTION_FORGOT, 3))
                views.setOnClickPendingIntent(R.id.btn_next, actionPendingIntent(ctx, ACTION_NEXT, 4))
                views.setOnClickPendingIntent(R.id.btn_prev, actionPendingIntent(ctx, ACTION_PREV, 5))
            }

            manager.updateAppWidget(widgetId, views)
        }

        private fun formatRemaining(ms: Long): String {
            val mins = ms / 60_000
            val hours = mins / 60
            val days = hours / 24
            return when {
                days >= 1 -> "$days ngày ${hours % 24} giờ"
                hours >= 1 -> "$hours giờ ${mins % 60} phút"
                else -> "${maxOf(1L, mins)} phút"
            }
        }
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        if (VocabRepository.isRevealed(context)) {
            VocabRepository.nextWord(context)
        }
        appWidgetIds.forEach { updateWidget(context, appWidgetManager, it) }
    }

    override fun onReceive(context: Context, intent: Intent) {
        super.onReceive(context, intent)
        when (intent.action) {
            ACTION_REVEAL -> {
                VocabRepository.setRevealed(context, true)
                updateAllWidgets(context)
            }
            ACTION_MASTERED -> {
                VocabRepository.markMastered(context)
                updateAllWidgets(context)
            }
            ACTION_FORGOT -> {
                VocabRepository.markForgotten(context)
                updateAllWidgets(context)
            }
            ACTION_NEXT -> {
                VocabRepository.nextWord(context)
                updateAllWidgets(context)
            }
            ACTION_PREV -> {
                VocabRepository.prevWord(context)
                updateAllWidgets(context)
            }
            ACTION_NEW_ROUND -> {
                VocabRepository.forceNewRound(context)
                updateAllWidgets(context)
            }
        }
    }
}
