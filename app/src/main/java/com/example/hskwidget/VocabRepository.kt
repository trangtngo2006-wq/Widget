package com.example.hskwidget

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

data class VocabWord(
    val hanzi: String,
    val pinyin: String,
    val meaning: String,
    val emoji: String = "✨",
    val exCn: String = "",
    val exPy: String = "",
    val exVi: String = "",
    var srsLevel: Int = 0,
    var roundDone: Boolean = false,
    var nextReview: Long = 0L
)

object VocabRepository {
    private const val PREF_NAME = "hsk_widget_prefs"
    private const val KEY_DATA = "decks_json"
    private const val KEY_CUR_DECK = "current_deck"
    private const val KEY_CUR_HANZI = "current_hanzi"
    private const val KEY_QUEUE = "review_queue_hanzi"
    private const val KEY_REVEALED = "is_revealed"
    private const val KEY_THEME = "theme_idx"

    private val SRS_DAYS = mapOf(1 to 1L, 2 to 3L, 3 to 7L, 4 to 15L, 5 to 30L)
    val THEMES = listOf("🌸 Đào Sữa", "🍵 Matcha", "☁️ Mây Xanh", "🌙 Ban Đêm")

    private fun prefs(ctx: Context) = ctx.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)

    fun getThemeIndex(ctx: Context): Int = prefs(ctx).getInt(KEY_THEME, 0)
    fun setThemeIndex(ctx: Context, idx: Int) {
        prefs(ctx).edit().putInt(KEY_THEME, idx).commit()
    }

    fun isRevealed(ctx: Context): Boolean = prefs(ctx).getBoolean(KEY_REVEALED, false)
    fun setRevealed(ctx: Context, revealed: Boolean) {
        prefs(ctx).edit().putBoolean(KEY_REVEALED, revealed).commit()
    }

    fun loadAllDecks(ctx: Context): LinkedHashMap<String, MutableList<VocabWord>> {
        val raw = prefs(ctx).getString(KEY_DATA, null)
        val map = LinkedHashMap<String, MutableList<VocabWord>>()
        if (!raw.isNullOrBlank()) {
            try {
                val obj = JSONObject(raw)
                val keys = obj.keys()
                while (keys.hasNext()) {
                    val deckName = keys.next()
                    val arr = obj.getJSONArray(deckName)
                    val list = mutableListOf<VocabWord>()
                    for (i in 0 until arr.length()) {
                        val w = arr.getJSONObject(i)
                        list.add(
                            VocabWord(
                                hanzi = w.optString("hanzi"),
                                pinyin = w.optString("pinyin"),
                                meaning = w.optString("meaning"),
                                emoji = w.optString("emoji", "✨").ifBlank { "✨" },
                                exCn = w.optString("ex_cn"),
                                exPy = w.optString("ex_py"),
                                exVi = w.optString("ex_vi"),
                                srsLevel = w.optInt("srs_level", 0),
                                roundDone = w.optBoolean("round_done", false),
                                nextReview = w.optLong("next_review", 0L)
                            )
                        )
                    }
                    map[deckName] = list
                }
            } catch (_: Exception) {
            }
        }
        if (map.isEmpty()) {
            map["Bài 1 (Mẫu)"] = mutableListOf(
                VocabWord("专心", "zhuānxīn", "Chuyên tâm, tập trung", "🎯", "学习的时候要专心，不要看手机。", "", "Khi học phải tập trung, đừng xem điện thoại."),
                VocabWord("积累", "jīlěi", "Tích lũy", "🧱", "记单词需要每天一点一点地积累。", "", "Nhớ từ vựng cần tích lũy từng chút một mỗi ngày."),
                VocabWord("效率", "xiàolǜ", "Hiệu suất, hiệu quả", "⚡", "我们需要提高工作和学习的效率。", "", "Chúng ta cần nâng cao hiệu suất học tập."),
                VocabWord("压力", "yālì", "Áp lực", "🏋️", "要是申请到奖学金，就能减轻经济压力。", "", "Nếu xin được học bổng sẽ giảm bớt áp lực kinh tế.")
            )
            saveAllDecks(ctx, map)
        }
        return map
    }

    fun saveAllDecks(ctx: Context, decks: Map<String, List<VocabWord>>) {
        val root = JSONObject()
        decks.forEach { (name, list) ->
            val arr = JSONArray()
            list.forEach { w ->
                arr.put(JSONObject().apply {
                    put("hanzi", w.hanzi)
                    put("pinyin", w.pinyin)
                    put("meaning", w.meaning)
                    put("emoji", w.emoji)
                    put("ex_cn", w.exCn)
                    put("ex_py", w.exPy)
                    put("ex_vi", w.exVi)
                    put("srs_level", w.srsLevel)
                    put("round_done", w.roundDone)
                    put("next_review", w.nextReview)
                })
            }
            root.put(name, arr)
        }
        prefs(ctx).edit().putString(KEY_DATA, root.toString()).commit()
    }

    fun getCurrentDeckName(ctx: Context): String {
        val decks = loadAllDecks(ctx)
        val saved = prefs(ctx).getString(KEY_CUR_DECK, null)
        return if (saved != null && decks.containsKey(saved)) saved else decks.keys.first()
    }

    fun setCurrentDeck(ctx: Context, deckName: String) {
        prefs(ctx).edit().putString(KEY_CUR_DECK, deckName).commit()
        rebuildQueue(ctx)
    }

    fun importJsonToDeck(ctx: Context, deckName: String, rawJson: String): Pair<Int, Int> {
        val cleaned = rawJson.trim()
            .removePrefix("```json").removePrefix("```")
            .removeSuffix("```").trim()
        val arr = JSONArray(cleaned)
        val decks = loadAllDecks(ctx)
        val list = decks.getOrPut(deckName) { mutableListOf() }
        val existing = list.map { it.hanzi }.toMutableSet()
        var added = 0
        var skipped = 0
        for (i in 0 until arr.length()) {
            val obj = arr.getJSONObject(i)
            val hz = obj.optString("hanzi").trim()
            if (hz.isBlank() || existing.contains(hz)) {
                skipped++
                continue
            }
            existing.add(hz)
            list.add(
                VocabWord(
                    hanzi = hz,
                    pinyin = obj.optString("pinyin").trim(),
                    meaning = obj.optString("meaning").trim(),
                    emoji = obj.optString("emoji", "✨").ifBlank { "✨" },
                    exCn = obj.optString("ex_cn").trim(),
                    exPy = obj.optString("ex_py").trim(),
                    exVi = obj.optString("ex_vi").trim()
                )
            )
            added++
        }
        if (added > 0) {
            saveAllDecks(ctx, decks)
            prefs(ctx).edit().putString(KEY_CUR_DECK, deckName).commit()
            rebuildQueue(ctx)
        }
        return added to skipped
    }

    fun deleteDeck(ctx: Context, deckName: String): Boolean {
        val decks = loadAllDecks(ctx)
        if (decks.size <= 1 || !decks.containsKey(deckName)) return false
        decks.remove(deckName)
        saveAllDecks(ctx, decks)
        prefs(ctx).edit().putString(KEY_CUR_DECK, decks.keys.first()).commit()
        rebuildQueue(ctx)
        return true
    }

    private fun getQueueList(ctx: Context): MutableList<String> {
        val raw = prefs(ctx).getString(KEY_QUEUE, "") ?: ""
        return if (raw.isBlank()) mutableListOf() else raw.split("||").filter { it.isNotBlank() }.toMutableList()
    }

    private fun saveQueueList(ctx: Context, queue: List<String>, currentHanzi: String?) {
        prefs(ctx).edit()
            .putString(KEY_QUEUE, queue.joinToString("||"))
            .putString(KEY_CUR_HANZI, currentHanzi ?: "")
            .commit()
    }

    fun rebuildQueue(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: mutableListOf()
        val now = System.currentTimeMillis()

        val notDone = words.filter { !it.roundDone }.shuffled().sortedBy { it.srsLevel }.toMutableList()
        val queueWords = if (notDone.isNotEmpty()) {
            notDone
        } else {
            val due = words.filter { it.nextReview <= now }
            if (due.isNotEmpty()) {
                due.forEach { it.roundDone = false }
                saveAllDecks(ctx, decks)
                due.shuffled().sortedBy { it.srsLevel }
            } else {
                emptyList()
            }
        }

        val queueHanzi = queueWords.map { it.hanzi }.toMutableList()
        val first = if (queueHanzi.isNotEmpty()) queueHanzi.removeAt(0) else null
        saveQueueList(ctx, queueHanzi, first)
        setRevealed(ctx, false)
    }

    data class WidgetState(
        val deckName: String,
        val currentWord: VocabWord?,
        val remainingCount: Int,
        val totalCount: Int,
        val nextReviewMillis: Long,
        val isRevealed: Boolean
    )

    fun getWidgetState(ctx: Context): WidgetState {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: emptyList()
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        var curWord = words.find { it.hanzi == curHz && !it.roundDone }
        val queue = getQueueList(ctx)

        if (curWord == null) {
            if (queue.isNotEmpty()) {
                val nextHz = queue.removeAt(0)
                curWord = words.find { it.hanzi == nextHz && !it.roundDone }
                saveQueueList(ctx, queue, curWord?.hanzi)
            } else if (words.any { !it.roundDone } || words.any { it.nextReview <= System.currentTimeMillis() }) {
                rebuildQueue(ctx)
                val newHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
                curWord = words.find { it.hanzi == newHz }
            }
        }

        val activeQueue = getQueueList(ctx).filter { hz -> words.any { it.hanzi == hz && !it.roundDone } }
        val remaining = activeQueue.size + (if (curWord != null) 1 else 0)
        val soonest = words.map { it.nextReview }.filter { it > System.currentTimeMillis() }.minOrNull() ?: 0L

        return WidgetState(deckName, curWord, remaining, words.size, soonest, isRevealed(ctx))
    }

    fun markMastered(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: return
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        val word = words.find { it.hanzi == curHz }
        if (word != null) {
            val newLvl = word.srsLevel + 1
            val days = SRS_DAYS[newLvl] ?: 30L
            word.srsLevel = newLvl
            word.roundDone = true
            word.nextReview = System.currentTimeMillis() + days * 86_400_000L
            saveAllDecks(ctx, decks)
        }
        advanceQueue(ctx, putCurrentBack = false, insertAt = -1)
    }

    fun markForgotten(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        val words = decks[deckName] ?: return
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        val word = words.find { it.hanzi == curHz }
        if (word != null) {
            word.srsLevel = 0
            word.roundDone = false
            word.nextReview = 0L
            saveAllDecks(ctx, decks)
        }
        advanceQueue(ctx, putCurrentBack = true, insertAt = 3)
    }

    fun nextWord(ctx: Context) {
        advanceQueue(ctx, putCurrentBack = true, insertAt = -1)
    }

    fun prevWord(ctx: Context) {
        val queue = getQueueList(ctx)
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        if (queue.isNotEmpty()) {
            val last = queue.removeAt(queue.lastIndex)
            if (curHz.isNotBlank()) queue.add(0, curHz)
            saveQueueList(ctx, queue, last)
        }
        setRevealed(ctx, false)
    }

    fun forceNewRound(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        decks[deckName]?.forEach { it.roundDone = false }
        saveAllDecks(ctx, decks)
        rebuildQueue(ctx)
    }

    fun resetSrs(ctx: Context) {
        val decks = loadAllDecks(ctx)
        val deckName = getCurrentDeckName(ctx)
        decks[deckName]?.forEach {
            it.srsLevel = 0
            it.roundDone = false
            it.nextReview = 0L
        }
        saveAllDecks(ctx, decks)
        rebuildQueue(ctx)
    }

    private fun advanceQueue(ctx: Context, putCurrentBack: Boolean, insertAt: Int) {
        val queue = getQueueList(ctx)
        val curHz = prefs(ctx).getString(KEY_CUR_HANZI, "") ?: ""
        if (putCurrentBack && curHz.isNotBlank()) {
            if (insertAt in 0..queue.size) queue.add(insertAt, curHz) else queue.add(curHz)
        }
        if (queue.isEmpty()) {
            saveQueueList(ctx, emptyList(), null)
            rebuildQueue(ctx)
        } else {
            val nextHz = queue.removeAt(0)
            saveQueueList(ctx, queue, nextHz)
            setRevealed(ctx, false)
        }
    }
}
